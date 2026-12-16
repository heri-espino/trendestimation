"""Publication-only detached axes; no timed workload or parameter selection."""
import csv,hashlib,json,importlib.util
from pathlib import Path
import numpy as np
from scipy.linalg import svd
from scipy.special import expit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator
HERE=Path(__file__).resolve().parent;OUT=HERE/"outputs"
NS=(32,64,128,256,512,1024,2048);MS=(100,400);CS=("cv","gcv","sure")
METHODS=("SVD","Right","Gram","Banded","Naive")
LABELS=("SVD","Right-only","Gram","Banded","Naive dense")
COLORS=("#0072B2","#009E73","#CC79A7","#D55E00","#555555");MARKERS=("o","s","D","^","v")
def read(p):
    with p.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def verify(folder):
    man=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,h in man["hashes"].items():
        data=(folder/name).read_bytes()
        candidates=[hashlib.sha256(data).hexdigest()]
        if name.endswith((".csv",".tex",".json",".svg")):
            candidates.extend(hashlib.sha256(b).hexdigest() for b in (data.replace(b"\r\n",b"\n"),data.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")))
        assert h in candidates,name
    return man
def style_axes(ax,offset=5):
    # Apply after scales, ticks and limits; preserve their values.
    limits=(ax.get_xlim(),ax.get_ylim())
    for side in ("top","right"):ax.spines[side].set_visible(False)
    for side,bounds in zip(("bottom","left"),limits):
        spine=ax.spines[side];spine.set_visible(True);spine.set_position(("outward",offset))
        spine.set_bounds(*bounds);spine.set_color("black");spine.set_linewidth(.8)
    ax.tick_params(axis="both",which="major",direction="out",length=3.5,width=.8,pad=3,labelsize=9)
    ax.xaxis.set_minor_locator(NullLocator());ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(False);ax.xaxis.labelpad=5;ax.yaxis.labelpad=5
    assert (ax.get_xlim(),ax.get_ylim())==limits
    return ax
def save(fig,name):
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=300)
    plt.close(fig)
def timing():
    folder=HERE.parent/"experiment027"/"presentation";man=verify(folder)
    rows=read(folder/"cell_summary.csv")
    def convert(row):
        for k in ("n","M"):row[k]=int(row[k])
        for metric in ("first_ms","total_ms"):
            row[metric+"_median"]=float(row[metric+"_median"]) if row[metric+"_median"] else None
            row[metric+"_count"]=int(row[metric+"_count"])
        return row
    summary=[convert(r) for r in rows]
    ix={(r["n"],r["M"],r["criterion"],r["method"]):r for r in summary}
    assert len(ix)==210
    for c in CS:
        original=(folder/f"timing_{c}.tex").read_text(encoding="utf-8")
        result=original.replace(r"{table*}",r"{table}").replace(r"\begin{tabular*}{\textwidth}","\\resizebox{\\linewidth}{!}{%\n\\begin{tabular*}{\\textwidth}").replace(r"\end{tabular*}",r"\end{tabular*}}")
        assert result.replace(r"{table}",r"{table*}").replace("\\resizebox{\\linewidth}{!}{%\n","").replace(r"\end{tabular*}}",r"\end{tabular*}")==original
        (OUT/f"timing_{c}.tex").write_text(result,encoding="utf-8")
    points=[];scales={}
    # Preserve linear full-range main figures; also archive log-scale views for visibility at small n.
    for metric,name,log in (("first_ms","first_score",False),("total_ms","total_elapsed",False),
                             ("first_ms","first_score_log",True),("total_ms","total_elapsed_log",True)):
        sc=man["scales"][name];low,high=sc["limits"];ticks=sc["ticks"];scales[name]=sc
        fig,axes=plt.subplots(2,3,figsize=(7.15,3.85),sharex=True,sharey=True)
        fig.subplots_adjust(left=.16,right=.98,bottom=.17,top=.83,hspace=.35,wspace=.30)
        for i,M in enumerate(MS):
            for j,c in enumerate(CS):
                ax=axes[i,j]
                for m,col,mk in zip(METHODS,COLORS,MARKERS):
                    rr=[ix[n,M,c,m] for n in NS];v=np.array([r[metric+"_median"] if r[metric+"_median"] is not None else np.nan for r in rr])
                    ax.plot(range(len(NS)),v,color=col,lw=1.2,alpha=.85)
                    for k,(row,y) in enumerate(zip(rr,v)):
                        points.append(dict(figure=name,metric=metric,n=NS[k],M=M,criterion=c,method=m,value_ms=None if np.isnan(y) else float(y),count=row[metric+"_count"]))
                        if np.isfinite(y):ax.plot(k,y,color=col,marker=mk,ls="none",ms=3.2,
                            markerfacecolor=col if row[metric+"_count"]==31 else "white",zorder=5)
                if log:ax.set_yscale("log")
                else:
                    ax.set_yticks(ticks)
                    ax.ticklabel_format(axis="y",style="sci",scilimits=(-2,4))
                ax.set(ylim=(low,high),xlim=(-.15,len(NS)-.85),xticks=range(len(NS)),xticklabels=[str(n) for n in NS])
                style_axes(ax)
                ax.tick_params(axis="x",bottom=True,labelbottom=i==1,labelsize=7,rotation=0)
                ax.tick_params(axis="y",left=True,labelleft=j==0,labelsize=8)
                if i==0:ax.set_title(c.upper(),fontsize=10,pad=6)
                if j==0:ax.set_ylabel(f"$M={M}$\nTime (ms)",labelpad=6)
                if i==1:ax.set_xlabel("$n$",labelpad=2)
        handles=[Line2D([0],[0],color=col,lw=1.2,marker=mk,ms=3.7,label=l) for col,mk,l in zip(COLORS,MARKERS,LABELS)]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.7)
        for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=300)
        plt.close(fig)
    assert len(points)==840
    assert points==json.loads((folder/"plotted_values.json").read_text(encoding="utf-8"))
    assert scales==man["scales"]
    (OUT/"plotted_values.json").write_text(json.dumps(points,indent=2)+"\n",encoding="utf-8")
    return scales
def beta_figure():
    # Reconstruct only the existing illustration's fixed curve and archived minima.
    # No stationary-point search, seed generation or model selection.
    folder=HERE.parent/"experiment005"/"outputs"
    rows=read(folder/"illustration_series.csv");roots=read(folder/"stationary.csv")
    x,f,y=(np.array([float(r[k]) for r in rows]) for k in ("x","signal","observation"))
    D=np.diff(np.eye(len(y)),n=3,axis=0)
    _,s,vt=svd(D,full_matrices=False,lapack_driver="gesvd");rho=s*s;V=vt.T;B=V**2;z=V.T@y
    ts=np.linspace(-15,35,6001);w=expit(np.log(rho)[:,None]+ts);Q=(V@(w*z[:,None]))/(B@w)
    fig,(a,b)=plt.subplots(1,2,figsize=(7.15,3.25),layout="constrained")
    a.scatter(x,y,s=12,color="#999999",label="Observations");a.plot(x,f,"k--",label="Signal")
    mins=[r for r in roots if r["type"]=="min"]
    for j,r in enumerate(mins):
        wr=expit(np.log(rho)+float(r["log_lambda"]));q=(V@(wr*z))/(B@wr)
        np.testing.assert_allclose([wr.mean(),np.sqrt(np.mean(q*q))],[float(r["smoothness"]),float(r["cv_rmse"])],rtol=1e-8,atol=1e-10)
        a.plot(x,y-V@(wr*z),color=COLORS[j%4],label=f"Minimum {j+1}")
    a.set(xlabel="$x$",ylabel="Value",title="(a) Competing trend fits");a.legend(frameon=False,fontsize=7)
    b.plot(w.mean(axis=0),np.sqrt(np.mean(Q*Q,axis=0)),color="#222222")
    for r in roots:b.scatter(float(r["smoothness"]),float(r["cv_rmse"]),s=22,color=COLORS[0] if r["type"]=="min" else "#777777")
    b.set(xlabel="Normalized smoothness",ylabel="CV RMSE",title="(b) Detected stationary points")
    for ax in (a,b):style_axes(ax)
    save(fig,"beta_illustration")
def forecast_figure():
    folder=HERE.parent/"experiment021"/"outputs";verify(folder)
    source=read(folder/"linear_forecast_series.csv");rows=read(folder/"forecast.csv")
    ORDERS=(1,2,3);CRITERIA=CS;n=89
    x=np.array([float(r["x"]) for r in source]);f=np.array([float(r["signal"]) for r in source]);y=np.array([float(r["observation"]) for r in source])
    paths={(d,c):np.array([float(r[f"d{d}_{c}"]) for r in source]) for d in ORDERS for c in CRITERIA}
    for row in rows:
        path=paths[int(row["d"]),row["criterion"]]
        for key,sel in (("history_rmse",slice(None,n)),("future_rmse",slice(n,None))):
            np.testing.assert_allclose(np.sqrt(np.mean((path[sel]-f[sel])**2)),float(row[key]),rtol=1e-10,atol=1e-12)
    spec=importlib.util.spec_from_file_location("forecast_style",HERE.parent/"experiment018"/"run.py")
    style=importlib.util.module_from_spec(spec);spec.loader.exec_module(style);style.ORDERS=ORDERS
    # Preserve the three-panel layout. Do not clip the RMSE bars at 7:
    # third-order errors exceed 130. Label small bars with their true values.
    fig=plt.figure(figsize=(7.15,3.8),layout="constrained")
    gs=fig.add_gridspec(2,2,width_ratios=[1.42,1])
    a=fig.add_subplot(gs[:,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,1])
    style.pathpanel(a,x,f,y,paths,"cv",True)
    a.set_title("(a) CV-selected fits (zoom)")
    a.legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    for ax,key,title in [(b,"history_rmse","(b) Historical RMSE"),(cax,"future_rmse","(c) Future RMSE")]:
        maximum=max(float(r[key]) for r in rows)
        for i,(c,col) in enumerate(zip(CRITERIA,style.COLORS)):
            vals=[float(next(r[key] for r in rows if int(r["d"])==d and r["criterion"]==c)) for d in ORDERS]
            bars=ax.bar(np.array(ORDERS)+(i-1)*.25,vals,.25,color=col,label=c.upper())
            if key=="future_rmse":
                ax.bar_label(bars,labels=[f"{v:.3g}" for v in vals],padding=2,fontsize=6,rotation=90)
        ax.set(title=title,xticks=ORDERS,ylabel="Signal RMSE",xlim=(.45,3.55),ylim=(0,1.30*maximum),yscale="linear")
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    b.legend(frameon=False,ncol=3,fontsize=7,loc="upper center")
    cax.set_xlabel("Difference order $d$")
    assert all(ax.get_yscale()=="linear" for ax in (a,b,cax))
    for ax in (a,b,cax):style_axes(ax)
    save(fig,"linear_forecast")
def main():
    OUT.mkdir(exist_ok=False)
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    scales=timing();beta_figure();forecast_figure()
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment030",timing_source="Experiment027",offset_points=5,points=840,scales=scales,forecast_paths=9,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}),indent=2)+"\n",encoding="utf-8")
    print("840 timing points and scales unchanged; nine archived forecast paths verified; fixed beta illustration reproduced; detached axes applied.")
if __name__=="__main__":main()
