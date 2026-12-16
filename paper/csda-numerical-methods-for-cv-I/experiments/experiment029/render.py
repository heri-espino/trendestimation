"""Render-only single-column manuscript layout from frozen aggregate and forecast records."""
import argparse,csv,hashlib,json,importlib.util,shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
METHODS=("SVD","Right","Gram","Banded","Naive")
LABELS=("SVD","Right-only","Gram","Banded","Naive")
COLORS=("#0072B2","#009E73","#CC79A7","#D55E00","#555555")
MARKERS=("o","s","D","^","v")
CS=("cv","gcv","sure");MS=(100,400)
def read(p):
    with p.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def verify(folder):
    man=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,h in man["hashes"].items():
        data=(folder/name).read_bytes()
        assert h in (hashlib.sha256(data).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")).hexdigest()) if name.endswith((".csv",".tex",".json",".svg")) else hashlib.sha256(data).hexdigest()==h,name
def save(fig,name):
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=300)
    plt.close(fig)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--source",choices=("experiment027","experiment028"),default="experiment027");args=ap.parse_args()
    folder=HERE.parent/args.source/"presentation";verify(folder)
    rows=read(folder/"cell_summary.csv");ns=sorted({int(r["n"]) for r in rows})
    assert ns==list((32,64,128,256,512,1024,2048) if args.source=="experiment027" else (32,64,128,256,512,1024,2048,4096))
    ix={(int(r["n"]),int(r["M"]),r["criterion"],r["method"]):r for r in rows}
    assert len(ix)==len(ns)*30
    OUT.mkdir(exist_ok=False)
    for c in CS:
        lines=[r"\begin{table}[pos=!tbp]",r"\centering\small",r"\setlength{\tabcolsep}{3pt}",
            r"\caption{"+c.upper()+r" median complete-search time and first-score latency (parentheses), in ms. Bold indicates the fastest median among cells with all 31 corresponding measurements.}",
            r"\label{tab:timing-"+c+"}",r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}rrrrrrr@{}}",r"\toprule",
            r"$n$ & $M$ & "+" & ".join(LABELS)+r"\\",r"\midrule"]
        for n in ns:
            for M in MS:
                cells=[]
                for m in METHODS:
                    row=ix[n,M,c,m];a=[]
                    if row.get("status")=="not_scheduled":
                        cells.append("--");continue
                    for k in ("total_ms","first_ms"):
                        v=row[k+"_median"];cnt=int(row[k+"_count"])
                        eligible=[float(ix[n,M,c,mm][k+"_median"]) for mm in METHODS if int(ix[n,M,c,mm][k+"_count"])==31]
                        val=float(v) if v else None
                        s="--" if val is None else (f"{val:.2f}" if val<10000 else f"{val:.2e}".replace("e+0","e").replace("e+","e"))
                        if k=="first_ms":s="("+s+")"
                        if cnt==31 and eligible and val==min(eligible):s=r"\textbf{"+s+"}"
                        if cnt!=31:s+=r"$^{"+str(cnt)+"/31}$"
                        a.append(s)
                    cells.append(r"\shortstack[r]{"+a[0]+r"\\"+a[1]+"}")
                lines.append((str(n) if M==100 else "")+" & "+str(M)+" & "+" & ".join(cells)+r"\\")
            if n!=ns[-1]:lines.append(r"\addlinespace[4pt]")
        lines.extend([r"\bottomrule",r"\end{tabular*}",r"\par\smallskip",r"\begin{minipage}{.98\linewidth}\footnotesize",
            r"Superscripts report counts below 31. Dashes for unscheduled backends are not failures. Shared inverse-map costs excluded; large values use scientific notation.",r"\end{minipage}",r"\end{table}"])
        (OUT/f"timing_{c}.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    points=[]
    for metric,name,log in (("first_ms","first_score",False),("total_ms","total_elapsed",False),("first_ms","first_score_log",True),("total_ms","total_elapsed_log",True)):
        vals=[float(r[metric+"_median"]) for r in rows if r[metric+"_median"]]
        if log:
            low=10.**np.floor(np.log10(min(vals)));high=10.**np.ceil(np.log10(max(vals)))
            if high<=low:high=10*low
        else:
            low=0;high=float(MaxNLocator(nbins=3,steps=[1,2,2.5,5,10]).tick_values(0,max(vals)*1.08)[-1])
        fig,axes=plt.subplots(6,1,figsize=(6.15,7.05),sharex=True,sharey=True)
        fig.subplots_adjust(left=.135,right=.975,bottom=.075,top=.935,hspace=.35)
        for i,(M,c) in enumerate((M,c) for M in MS for c in CS):
            ax=axes[i]
            for m,col,mk in zip(METHODS,COLORS,MARKERS):
                rr=[ix[n,M,c,m] for n in ns]
                v=np.array([float(row[metric+"_median"]) if row[metric+"_median"] else np.nan for row in rr])
                ax.plot(range(len(ns)),v,color=col,lw=1.1)
                for j,(row,y) in enumerate(zip(rr,v)):
                    points.append(dict(figure=name,metric=metric,n=ns[j],M=M,criterion=c,method=m,value_ms=None if np.isnan(y) else float(y),count=int(row[metric+"_count"])))
                    if np.isfinite(y):ax.plot(j,y,color=col,marker=mk,ls="none",ms=3.5,markerfacecolor=col if int(row[metric+"_count"])==31 else "white")
            if log:ax.set_yscale("log")
            else:
                ax.yaxis.set_major_locator(MaxNLocator(nbins=3))
                ax.ticklabel_format(axis="y",style="sci",scilimits=(-2,4))
            ax.set(ylim=(low,high),xlim=(-.15,len(ns)-.85),xticks=range(len(ns)),xticklabels=[str(n) for n in ns])
            ax.set_title(f"{c.upper()} — $M={M}$",loc="left",fontsize=9,pad=2)
            ax.tick_params(axis="both",labelsize=8)
            ax.grid(axis="y",alpha=.15);ax.set_axisbelow(True);ax.minorticks_off()
            for side in ("left","bottom"):ax.spines[side].set_color("black");ax.spines[side].set_visible(True)
        fig.supylabel("Time (ms)",x=.018,fontsize=10)
        axes[-1].set_xlabel("Sample size $n$")
        fig.legend(handles=[Line2D([0],[0],color=col,marker=mk,label=l,lw=1.1,ms=3.5) for col,mk,l in zip(COLORS,MARKERS,LABELS)],loc="upper center",ncol=5,frameon=False,fontsize=8)
        save(fig,name)
    assert len(points)==4*len(rows)
    for point in points:
        row=ix[point["n"],point["M"],point["criterion"],point["method"]]
        assert point["value_ms"]==(float(row[point["metric"]+"_median"]) if row[point["metric"]+"_median"] else None)
    (OUT/"plotted_values.json").write_text(json.dumps(points,indent=2)+"\n",encoding="utf-8")
    # Replot only the nine frozen paths and RMSE values, not the selection.
    fdir=HERE.parent/"experiment021"/"outputs";verify(fdir)
    src=read(fdir/"linear_forecast_series.csv");scores=read(fdir/"forecast.csv")
    x=np.array([float(r["x"]) for r in src]);f=np.array([float(r["signal"]) for r in src]);y=np.array([float(r["observation"]) for r in src])
    orders=(1,2,3);n=89
    paths={(d,c):np.array([float(r[f"d{d}_{c}"]) for r in src]) for d in orders for c in CS}
    assert len(src)==128 and len(scores)==9
    for row in scores:
        path=paths[int(row["d"]),row["criterion"]]
        for key,sel in (("history_rmse",slice(None,n)),("future_rmse",slice(n,None))):
            np.testing.assert_allclose(np.sqrt(np.mean((path[sel]-f[sel])**2)),float(row[key]),rtol=1e-10,atol=1e-12)
    fig,(a,b,cax)=plt.subplots(3,1,figsize=(6.15,6.35),layout="constrained")
    spec=importlib.util.spec_from_file_location("forecast_style",HERE.parent/"experiment018"/"run.py")
    style=importlib.util.module_from_spec(spec);spec.loader.exec_module(style);style.ORDERS=orders
    style.pathpanel(a,x,f,y,paths,"cv",True);a.set_title("(a) CV-selected fits (zoom)");a.legend(ncol=3,fontsize=7,frameon=False,loc="upper left")
    for ax,key,title in [(b,"history_rmse","(b) Historical RMSE"),(cax,"future_rmse","(c) Future RMSE")]:
        maximum=max(float(row[key]) for row in scores)
        for i,(c,col) in enumerate(zip(CS,style.COLORS)):
            vals=[float(next(row[key] for row in scores if int(row["d"])==d and row["criterion"]==c)) for d in orders]
            bars=ax.bar(np.array(orders)+(i-1)*.25,vals,.25,color=col,label=c.upper())
            if key=="future_rmse":ax.bar_label(bars,labels=[f"{v:.3g}" for v in vals],padding=2,fontsize=7)
        ax.set(title=title,xticks=orders,ylabel="Signal RMSE",xlim=(.45,3.55),ylim=(0,1.30*maximum),yscale="linear")
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    b.legend(frameon=False,ncol=3,fontsize=8,loc="upper center");cax.set_xlabel("Difference order $d$")
    save(fig,"linear_forecast")
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment029",timing_source=args.source,points=len(points),forecast_paths=9,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}),indent=2)+"\n",encoding="utf-8")
    print(f"Verified and re-rendered {len(rows)} timing cells, {len(points)} plotted values, nine forecast paths.")
if __name__=="__main__":main()
