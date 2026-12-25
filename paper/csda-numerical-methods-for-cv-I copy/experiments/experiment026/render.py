"""Render matched medians and verify candidate records independently."""
import csv,gzip,hashlib,json,statistics
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
HERE=Path(__file__).resolve().parent;DATA=HERE/"outputs";OUT=HERE/"presentation"
NS=(32,64,128,256,512);MS=(100,400);CS=("cv","gcv","sure")
METHODS=("SVD","Right","Gram","Banded","Naive")
LABELS=("SVD","Right-only","Gram","Banded","Naive dense")
COLORS=("#0072B2","#009E73","#CC79A7","#D55E00","#555555");MARKERS=("o","s","D","^","v")
METRICS=("profile_error","selected_score_error","fit_error","fit_rmse_vs_svd","smoothness_error","regret","signal_rmse")
def savecsv(name,rows):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sci(v):
    if v is None:return "--"
    if v==0:return "$0$"
    a,b=f"{v:.2e}".split("e")
    return "$"+a+r"\times10^{"+str(int(b))+"}$"
def aggregate(g):
    row=dict(scheduled=len(g),complete=sum(r["status"]=="complete" for r in g),compared=sum(r["same_minimum"]!="" for r in g),same_minimum=sum(r["same_minimum"]=="1" for r in g))
    for k in ("first_ms","total_ms",*METRICS):
        v=[float(r[k]) for r in g if r[k]!=""]
        row[k+"_count"]=len(v);row[k+"_median"]=statistics.median(v) if v else None;row[k+"_max"]=max(v) if v else None
        if k in ("first_ms","total_ms"):
            row[k+"_q25"]=float(np.quantile(v,.25)) if v else None
            row[k+"_q75"]=float(np.quantile(v,.75)) if v else None
    return row
def main():
    man=json.loads((DATA/"manifest.json").read_text(encoding="utf-8"))
    for name,h in man["hashes"].items():assert hashlib.sha256((DATA/name).read_bytes()).hexdigest()==h,name
    with (DATA/"raw_timings.csv").open(newline="",encoding="utf-8") as f:rows=list(csv.DictReader(f))
    assert len(rows)==4650
    groups=defaultdict(list);lookup={}
    def key(r):return (int(r["n"]),int(r["M"]),r["criterion"],r["method"])
    for r in rows:
        k=key(r);seed=int(r["seed"]);assert (k,seed) not in lookup;lookup[k,seed]=r;groups[k].append(r)
        assert r["status"] in ("complete","failed")
        if r["status"]=="complete":assert int(r["completed"])==k[1] and float(r["total_ms"])>0
    assert len(groups)==150 and all({int(r["seed"]) for r in g}==set(range(31)) for g in groups.values())
    count=0;counts=defaultdict(int);best={}
    with gzip.open(DATA/"candidate_scores.csv.gz","rt",encoding="utf-8",newline="") as f:
        for r in csv.DictReader(f):
            k=(key(r),int(r["seed"]));counts[k]+=1;count+=1;assert int(r["index"])==counts[k]
            score=float(r["score"]);assert np.isfinite(score)
            if k not in best or score<best[k][0]:best[k]=(score,int(r["index"]))
    assert count==man["completed"]
    for k,r in lookup.items():
        assert counts[k]==int(r["completed"])
        if r["status"]=="complete":assert best[k]==(float(r["best_score"]),int(r["best_index"]))
    with np.load(DATA/"selected_fits.npz") as fits,np.load(DATA/"series.npz") as series:
        assert len(fits.files)==man["complete_searches"]
        for r in rows:
            if r["status"]!="complete":continue
            n,M,c,m=key(r);seed=int(r["seed"]);f=fits[f"{c}_{n}_{M}_{seed}_{m}"]
            assert f.shape==(n,) and np.all(np.isfinite(f))
            np.testing.assert_allclose(float(r["signal_rmse"]),np.sqrt(np.mean((f-series[f"signal_{n}"])**2)),rtol=1e-13,atol=1e-15)
    OUT.mkdir(exist_ok=False)
    ix={k:aggregate(g) for k,g in groups.items()}
    summary=[dict(n=n,M=M,criterion=c,method=m,**ix[n,M,c,m]) for n in NS for M in MS for c in CS for m in METHODS]
    savecsv("cell_summary.csv",summary)
    global_rows=[dict(method=m,**aggregate([r for r in rows if r["method"]==m])) for m in METHODS]
    savecsv("accuracy_summary.csv",global_rows)
    for c in CS:
        lines=[r"\begin{table*}[pos=!tbp]",r"\centering\footnotesize",r"\setlength{\tabcolsep}{2.5pt}",
            r"\caption{"+c.upper()+r" median complete-search time and first-score latency (parentheses), in ms. Bold indicates the fastest median among cells with all 31 corresponding measurements.}",
            r"\label{tab:timing-"+c+"}",r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}rrrrrrrrrrr@{}}",r"\toprule",
            " $n$ & "+" & ".join(r"\multicolumn{2}{c}{"+l+"}" for l in LABELS)+r"\\",
            " ".join(r"\cmidrule(lr){"+f"{2+2*i}-{3+2*i}"+"}" for i in range(5)),
            " & "+" & ".join(["100","400"]*5)+r"\\",r"\midrule"]
        for n in NS:
            cells=[]
            for m in METHODS:
                for M in MS:
                    r=ix[n,M,c,m];a=[]
                    for k in ("total_ms","first_ms"):
                        v=r[k+"_median"];cnt=r[k+"_count"]
                        eligible=[ix[n,M,c,mm][k+"_median"] for mm in METHODS if ix[n,M,c,mm][k+"_count"]==31]
                        s="--" if v is None else f"{v:.2f}"
                        if k=="first_ms":s="("+s+")"
                        if cnt==31 and eligible and v==min(eligible):s=r"\textbf{"+s+"}"
                        if cnt!=31:s+=r"$^{"+str(cnt)+"/31}$"
                        a.append(s)
                    cells.append(r"\shortstack[r]{"+a[0]+r"\\"+a[1]+"}")
            lines.append(str(n)+" & "+" & ".join(cells)+r"\\")
            if n!=NS[-1]:lines.append(r"\addlinespace[4pt]")
        lines.extend([r"\bottomrule",r"\end{tabular*}",r"\par\smallskip",r"\begin{minipage}{.98\textwidth}\footnotesize",
            r"Superscripts report measurement counts when fewer than 31 are available. Partial elapsed times are archived separately; shared inverse-map costs excluded.",r"\end{minipage}",r"\end{table*}"])
        (OUT/f"timing_{c}.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    points=[];scales={}
    for metric,name,limit in (("first_ms","first_score",None),("total_ms","total_elapsed",1000),("total_ms","total_elapsed_full",None)):
        vals=[r[metric+"_median"] for r in summary if r[metric+"_median"] is not None]
        ticks=MaxNLocator(nbins=4,steps=[1,2,2.5,5,10]).tick_values(0,max(vals)*1.08 if vals else 1)
        if limit is not None:ticks=np.arange(0,1001,250)
        high=float(ticks[-1]);scales[name]=dict(limits=[0,high],ticks=ticks.tolist())
        fig,axes=plt.subplots(2,3,figsize=(7.15,3.65),sharex=True,sharey=True)
        fig.subplots_adjust(left=.125,right=.985,bottom=.13,top=.83,hspace=.19,wspace=.13)
        for i,M in enumerate(MS):
            for j,c in enumerate(CS):
                ax=axes[i,j];labels=[]
                for m,col,mk in zip(METHODS,COLORS,MARKERS):
                    rr=[ix[n,M,c,m] for n in NS];v=np.array([r[metric+"_median"] if r[metric+"_median"] is not None else np.nan for r in rr])
                    ax.plot(range(5),v,color=col,lw=1.2,alpha=.85)
                    for k,(r,y) in enumerate(zip(rr,v)):
                        points.append(dict(figure=name,metric=metric,n=NS[k],M=M,criterion=c,method=m,value_ms=None if np.isnan(y) else float(y),count=r[metric+"_count"]))
                        if not np.isfinite(y):continue
                        if y>high:
                            prev=v[k-1] if k else np.nan
                            cross=k-1+(high-prev)/(y-prev) if np.isfinite(prev) and prev<high else k
                            ax.annotate("",xy=(cross,high*.995),xytext=(cross-.025,high*.94),
                                arrowprops=dict(arrowstyle="-|>",color=col,lw=1),annotation_clip=False)
                            labels.append((col,f"{m} ({NS[k]}): {y:.0f}"))
                        else:ax.plot(k,y,color=col,marker=mk,ls="none",ms=3.7,
                            markerfacecolor=col if r[metric+"_count"]==31 else "white",zorder=5)
                for idx,(col,label) in enumerate(labels):
                    ax.text(.04,.96-idx*.105,label+" ms",transform=ax.transAxes,ha="left",va="top",fontsize=6.6,color=col,
                        bbox=dict(facecolor="white",edgecolor="none",pad=.5))
                ax.set(ylim=(0,high),yticks=ticks,xlim=(-.15,4.15),xticks=range(5),xticklabels=[str(n) for n in NS])
                for side in ("bottom","left"):
                    ax.spines[side].set_visible(True);ax.spines[side].set_color("black");ax.spines[side].set_linewidth(.8)
                ax.tick_params(axis="x",bottom=i==1,labelbottom=i==1,labelsize=8)
                ax.tick_params(axis="y",left=j==0,labelleft=j==0,labelsize=8)
                if i==0:ax.set_title(c.upper(),fontsize=10,pad=6)
                if j==0:ax.set_ylabel(f"$M={M}$\nTime (ms)",labelpad=6)
                if i==1:ax.set_xlabel("$n$",labelpad=2)
                ax.grid(axis="y",alpha=.15,lw=.55);ax.set_axisbelow(True)
        handles=[Line2D([0],[0],color=col,lw=1.2,marker=mk,ms=3.7,label=l) for col,mk,l in zip(COLORS,MARKERS,LABELS)]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.7)
        for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=300)
        plt.close(fig)
    assert len(points)==450
    (OUT/"plotted_values.json").write_text(json.dumps(points,indent=2)+"\n",encoding="utf-8")
    total=sum(r["complete"] for r in global_rows);comp=sum(r["compared"] for r in global_rows[1:]);agree=sum(r["same_minimum"] for r in global_rows[1:])
    finding=f"{total:,} of 4,650 searches completed; {count:,} of 1,162,500 scheduled scores were computed. "
    finding+=f"Among {comp:,} completed nonreference searches with a completed paired SVD search, {agree:,} selected the same grid index. "
    finding+="Median and maximum scaled criterion-profile and selected-fit discrepancies are agreements, not errors against an exact solution."
    for r,label in zip(global_rows[1:],LABELS[1:]):
        finding+=f" {label}: profile median {sci(r['profile_error_median'])}, max {sci(r['profile_error_max'])}; fit median {sci(r['fit_error_median'])}, max {sci(r['fit_error_max'])}; max smoothness difference {sci(r['smoothness_error_max'])}."
    (OUT/"findings.tex").write_text(finding+"\n",encoding="utf-8")
    (OUT/"abstract_result.tex").write_text(f"The campaign completed {total:,} of 4,650 searches; {agree:,} of {comp:,} paired nonreference searches selected the reference grid minimizer.",encoding="utf-8")
    (OUT/"environment.tex").write_text(f"The runs use Windows, Python {man['python']}, NumPy {man['numpy']}, SciPy {man['scipy']} and one BLAS thread.",encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment026",source=man["source_commit"],cells=len(summary),points=len(points),scales=scales,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()}),indent=2)+"\n",encoding="utf-8")
    print(f"Verified {len(rows)} searches, {count} candidate scores and {len(summary)} cells.")
if __name__=="__main__":main()
