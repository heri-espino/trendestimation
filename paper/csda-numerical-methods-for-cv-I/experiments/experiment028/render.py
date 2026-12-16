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
HERE=Path(__file__).resolve().parent;DATA=HERE/"shards";OUT=HERE/"presentation"
NS=(32,64,128,256,512,1024,2048,4096);MS=(100,400);CS=("cv","gcv","sure")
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
    sources=[HERE.parent/"experiment026"/"outputs"]+[HERE.parent/"experiment027"/"shards"/f"n{n}-{c}-M{M}" for n in (1024,2048) for c in CS for M in MS]+[DATA/f"n4096-{c}-M{M}" for c in CS for M in MS]
    rows=[];count=0;manifests=[];series_seen={};grid_seen={}
    def key(r):return (int(r["n"]),int(r["M"]),r["criterion"],r["method"])
    for folder in sources:
        man=json.loads((folder/"manifest.json").read_text(encoding="utf-8"));manifests.append(man)
        for name,h in man["hashes"].items():
            data=(folder/name).read_bytes()
            assert h in (hashlib.sha256(data).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest(),
                hashlib.sha256(data.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")).hexdigest()) if name.endswith(".csv") else hashlib.sha256(data).hexdigest()==h,name
        with (folder/"raw_timings.csv").open(newline="",encoding="utf-8") as f:batch=list(csv.DictReader(f))
        lookup={(key(r),int(r["seed"])):r for r in batch}
        assert len(lookup)==len(batch)==man["searches"]
        assert sum(int(r["planned"]) for r in batch)==man["scheduled"]
        counts=defaultdict(int);best={};local_count=0
        with gzip.open(folder/"candidate_scores.csv.gz","rt",encoding="utf-8",newline="") as f:
            for row in csv.DictReader(f):
                k=(key(row),int(row["seed"]));counts[k]+=1;local_count+=1
                assert int(row["index"])==counts[k] and k in lookup
                score=float(row["score"]);assert np.isfinite(score)
                if k not in best or score<best[k][0]:best[k]=(score,int(row["index"]))
        assert local_count==man["completed"]
        count+=local_count
        for k,row in lookup.items():
            assert counts[k]==int(row["completed"])
            assert row["status"] in ("complete","failed")
            if row["status"]=="complete":
                assert int(row["completed"])==k[0][1] and float(row["total_ms"])>0
                assert best[k]==(float(row["best_score"]),int(row["best_index"]))
        with (folder/"grids.csv").open(newline="",encoding="utf-8") as f:
            for row in csv.DictReader(f):
                k=(int(row["n"]),int(row["M"]),int(row["index"]))
                v=float(row["lambda_"])
                if k in grid_seen:np.testing.assert_allclose(v,grid_seen[k],rtol=1e-12,atol=0)
                else:grid_seen[k]=v
        with np.load(folder/"selected_fits.npz") as fits,np.load(folder/"series.npz") as series:
            assert len(fits.files)==man["complete_searches"]
            for name in series.files:
                arr=series[name]
                if name in series_seen:np.testing.assert_array_equal(arr,series_seen[name])
                else:series_seen[name]=arr
            for row in batch:
                if row["status"]!="complete":continue
                n,M,c,m=key(row);seed=int(row["seed"]);f=fits[f"{c}_{n}_{M}_{seed}_{m}"]
                assert f.shape==(n,) and np.all(np.isfinite(f))
                np.testing.assert_allclose(float(row["signal_rmse"]),np.sqrt(np.mean((f-series[f"signal_{n}"])**2)),rtol=1e-13,atol=1e-15)
        rows.extend(batch)
    assert len(rows)==7254 and sum(int(r["planned"]) for r in rows)==1813500
    assert len({(key(r),int(r["seed"])) for r in rows})==7254
    assert len(grid_seen)==4000
    groups=defaultdict(list)
    for row in rows:groups[key(row)].append(row)
    assert len(groups)==234 and all({int(r["seed"]) for r in g}==set(range(31)) for g in groups.values())
    assert len({m["source_commit"] for m in manifests[1:13]})==1
    assert len({m["source_commit"] for m in manifests[13:]})==1
    assert all(m.get("methods")==list(METHODS[:4]) for m in manifests[13:])
    assert all((4096,M,c,"Naive") not in groups for c in CS for M in MS)
    assert set(groups)=={(n,M,c,m) for n in NS for M in MS for c in CS for m in METHODS if n!=4096 or m!="Naive"}
    assert all(m["runner"]=="PCAG103A-08" for m in manifests)
    OUT.mkdir(exist_ok=False)
    ix={k:dict(status="scheduled",**aggregate(g)) for k,g in groups.items()}
    for c in CS:
        for M in MS:ix[4096,M,c,"Naive"]=dict(status="not_scheduled",**aggregate([]))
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
                    if r["status"]=="not_scheduled":
                        cells.append(r"\multicolumn{1}{c}{--}");continue
                    for k in ("total_ms","first_ms"):
                        v=r[k+"_median"];cnt=r[k+"_count"]
                        eligible=[ix[n,M,c,mm][k+"_median"] for mm in METHODS if ix[n,M,c,mm][k+"_count"]==31]
                        s="--" if v is None else (f"{v:.2f}" if v<10000 else f"{v:.2e}".replace("e+0","e").replace("e+","e"))
                        if k=="first_ms":s="("+s+")"
                        if cnt==31 and eligible and v==min(eligible):s=r"\textbf{"+s+"}"
                        if cnt!=31:s+=r"$^{"+str(cnt)+"/31}$"
                        a.append(s)
                    cells.append(r"\shortstack[r]{"+a[0]+r"\\"+a[1]+"}")
            lines.append(str(n)+" & "+" & ".join(cells)+r"\\")
            if n!=NS[-1]:lines.append(r"\addlinespace[4pt]")
        lines.extend([r"\bottomrule",r"\end{tabular*}",r"\par\smallskip",r"\begin{minipage}{.98\textwidth}\footnotesize",
            r"Superscripts report measurement counts when fewer than 31 are available. Dashes at $n=4096$ for Naive indicate not scheduled. Large values use scientific notation; partial elapsed times archived separately; shared inverse-map costs excluded.",r"\end{minipage}",r"\end{table*}"])
        (OUT/f"timing_{c}.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    points=[];scales={}
    # Preserve linear full-range main figures; also archive log-scale views for visibility at small n.
    for metric,name,log in (("first_ms","first_score",False),("total_ms","total_elapsed",False),
                             ("first_ms","first_score_log",True),("total_ms","total_elapsed_log",True)):
        vals=[r[metric+"_median"] for r in summary if r[metric+"_median"] is not None]
        if log:
            low=10.**np.floor(np.log10(min(vals)));high=10.**np.ceil(np.log10(max(vals)))
            if high<=low:high=low*10
            ticks=None
        else:
            low=0.;ticks=MaxNLocator(nbins=4,steps=[1,2,2.5,5,10]).tick_values(0,max(vals)*1.08)
            high=float(ticks[-1])
        scales[name]=dict(limits=[float(low),float(high)],ticks=None if ticks is None else ticks.tolist(),yscale="log" if log else "linear")
        fig,axes=plt.subplots(2,3,figsize=(7.15,3.85),sharex=True,sharey=True)
        fig.subplots_adjust(left=.135,right=.985,bottom=.15,top=.83,hspace=.19,wspace=.13)
        for i,M in enumerate(MS):
            for j,c in enumerate(CS):
                ax=axes[i,j]
                for m,col,mk in zip(METHODS,COLORS,MARKERS):
                    rr=[ix[n,M,c,m] for n in NS];v=np.array([r[metric+"_median"] if r[metric+"_median"] is not None else np.nan for r in rr])
                    ax.plot(range(len(NS)),v,color=col,lw=1.2,alpha=.85)
                    for k,(row,y) in enumerate(zip(rr,v)):
                        points.append(dict(figure=name,metric=metric,n=NS[k],M=M,criterion=c,method=m,value_ms=None if np.isnan(y) else float(y),count=row[metric+"_count"],status=row["status"]))
                        if np.isfinite(y):ax.plot(k,y,color=col,marker=mk,ls="none",ms=3.2,
                            markerfacecolor=col if row[metric+"_count"]==31 else "white",zorder=5)
                if log:ax.set_yscale("log")
                else:
                    ax.set_yticks(ticks)
                    ax.ticklabel_format(axis="y",style="sci",scilimits=(-2,4))
                ax.set(ylim=(low,high),xlim=(-.15,len(NS)-.85),xticks=range(len(NS)),xticklabels=[str(n) for n in NS])
                for side in ("bottom","left"):
                    ax.spines[side].set_visible(True);ax.spines[side].set_color("black");ax.spines[side].set_linewidth(.8)
                ax.tick_params(axis="x",bottom=i==1,labelbottom=i==1,labelsize=6,rotation=0)
                ax.tick_params(axis="y",left=j==0,labelleft=j==0,labelsize=8)
                ax.minorticks_off()
                if i==0:ax.set_title(c.upper(),fontsize=10,pad=6)
                if j==0:ax.set_ylabel(f"$M={M}$\nTime (ms)",labelpad=6)
                if i==1:ax.set_xlabel("$n$",labelpad=2)
                ax.grid(axis="y",alpha=.15,lw=.55);ax.set_axisbelow(True)
        handles=[Line2D([0],[0],color=col,lw=1.2,marker=mk,ms=3.7,label=l) for col,mk,l in zip(COLORS,MARKERS,LABELS)]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.7)
        for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=300)
        plt.close(fig)
    assert len(points)==960
    (OUT/"plotted_values.json").write_text(json.dumps(points,indent=2)+"\n",encoding="utf-8")
    total=sum(r["complete"] for r in global_rows);comp=sum(r["compared"] for r in global_rows[1:]);agree=sum(r["same_minimum"] for r in global_rows[1:])
    finding=f"{total:,} of 7,254 searches completed; {count:,} of 1,813,500 scheduled scores were computed. "
    finding+=f"Among {comp:,} completed nonreference searches with a completed paired SVD search, {agree:,} selected the same grid index. "
    finding+="Median and maximum scaled criterion-profile and selected-fit discrepancies are agreements, not errors against an exact solution."
    for r,label in zip(global_rows[1:],LABELS[1:]):
        finding+=f" {label}: profile median {sci(r['profile_error_median'])}, max {sci(r['profile_error_max'])}; fit median {sci(r['fit_error_median'])}, max {sci(r['fit_error_max'])}; max smoothness difference {sci(r['smoothness_error_max'])}."
    (OUT/"findings.tex").write_text(finding+"\n",encoding="utf-8")
    (OUT/"abstract_result.tex").write_text(f"The campaign completed {total:,} of 7,254 searches; {agree:,} of {comp:,} paired nonreference searches selected the reference grid minimizer.",encoding="utf-8")
    (OUT/"environment.tex").write_text("All runs use PCAG103A-08 under Windows and one BLAS thread; exact software versions for each campaign are archived.",encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment028",sources=[{"source_commit":m["source_commit"],"n":m.get("n"),"M":m.get("M"),"criterion":m.get("criterion"),"searches":m["searches"]} for m in manifests],cells=len(summary),scheduled_cells=len(groups),not_scheduled_cells=6,points=len(points),scales=scales,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()}),indent=2)+"\n",encoding="utf-8")
    print(f"Verified {len(rows)} searches, {count} candidate scores and {len(summary)} cells.")
if __name__=="__main__":main()
