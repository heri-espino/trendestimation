"""Paired 100/400-candidate benchmark. Reuse frozen backend implementation, not timings."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, math, os, platform, subprocess, sys
from pathlib import Path
import numpy as np
import scipy
from threadpoolctl import threadpool_limits, threadpool_info
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"outputs"
spec=importlib.util.spec_from_file_location("exp012",HERE.parent/"experiment012"/"publication.py")
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
e,old=b.e,b.old
NS=(32,64,128,256,512)
MS=(100,400)
METHODS=b.METHODS
LABELS=b.LABELS
CRITERIA=e.CRITERIA
SEEDS=e.SEEDS
COLORS=b.COLORS
STRICT=e.STRICT
RELAXED=1e-6

def write(name,rows):
    assert rows
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def put(name,s):
    (OUT/name).write_text(s.rstrip()+"\n",encoding="utf-8")

def group(rows,M,n,c,m):
    return [r for r in rows if r["M"]==M and r["n"]==n and r["criterion"]==c and r["method"]==m and r["protocol"]=="strict"]

def goodmedian(rows,M,n,c,m):
    g=group(rows,M,n,c,m)
    return e.med([float(r["total_ms"]) for r in g]) if len(g)==3 and all(r["status"]=="ok" for r in g) else None

def render(rows):
    old.style()
    # Single compact table with separate blocks for the two workloads.
    lines=[r"\begin{table*}[pos=!tbp]",r"\centering\scriptsize",r"\setlength{\tabcolsep}{3pt}",
        r"\caption{Median elapsed time (first-score latency) in ms for the two common smoothness grids. Three realizations per cell; status groups are kept separate.}",
        r"\label{tab:matched-timing}",r"\begin{tabular}{@{}rrlllll@{}}",r"\toprule",
        r"$n$ & Score & SVD & Right-only & Gram & Banded & Naive dense\\",r"\midrule"]
    for M in MS:
        lines.append(r"\multicolumn{7}{l}{\textbf{$M="+str(M)+r"$}}\\")
        for n in NS:
            for c in CRITERIA:
                lines.append(" & ".join([str(n),c.upper()]+[e.fmt_group(group(rows,M,n,c,m)) for m in METHODS])+r"\\")
        if M!=MS[-1]:lines.append(r"\midrule")
    lines += [r"\bottomrule",r"\end{tabular}",r"\par\smallskip",
        r"\begin{minipage}{.98\textwidth}\footnotesize",
        r"$^{*}$ Time to termination; $^{\dagger}$ completed but failed numerical parity. Shared inverse-map cost excluded. First-score latency includes preparation.",
        r"\end{minipage}",r"\end{table*}"]
    put("timing_table.tex","\n".join(lines))
    # Use the same scale for corresponding panels across both figures.
    def vals(M,c,key,m,flag):
        ret=[]
        for n in NS:
            g=group(rows,M,n,c,m)
            if key=="first_ms":
                q=[float(r[key]) for r in g if r[key]!=""] if flag=="" else []
            else:
                q=[e.elapsed(r) for r in g if e.mark(r)==flag]
            ret.append(e.med(q) if q else np.nan)
        return ret
    settings={}
    for c in CRITERIA:
        for key in ("first_ms","elapsed"):
            y=np.array([v for M in MS for m in METHODS for flag in ("","*","dagger") for v in vals(M,c,key,m,flag)])
            y=y[np.isfinite(y)&(y>0)]
            lo,hi=np.log2(y.min()),np.log2(y.max())
            step=max(1,math.ceil((hi-lo)/5))
            ticks=2.**np.arange(math.ceil(lo/step)*step,math.floor(hi/step)*step+1,step)
            settings[c,key]=(2**(lo-.35),2**(hi+.35),ticks)
    for M in MS:
        fig,axes=plt.subplots(2,2,figsize=(7.15,4.5),layout="constrained")
        for ax,(c,key) in zip(axes.flat,[(c,k) for k in ("first_ms","elapsed") for c in CRITERIA]):
            for m,label,color in zip(METHODS,LABELS,COLORS):
                for flag,marker,ls in (("","o","-"),("*","*","--"),("dagger","x",":")):
                    ax.plot(NS,vals(M,c,key,m,flag),marker=marker,ls=ls,color=color,
                            ms=4 if flag=="" else 6,lw=1.4,label=label if flag=="" else None)
            low,high,ticks=settings[c,key]
            ax.set_yscale("log",base=2)
            ax.set_ylim(low,high)
            ax.yaxis.set_major_locator(FixedLocator(ticks))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f"{v:g}"))
            ax.yaxis.set_minor_locator(NullLocator())
            ax.set(xlim=(15,530),xticks=NS,xlabel="$n$",ylabel="Time (ms)",
                   title=c.upper()+(" first score" if key=="first_ms" else " total elapsed"))
            ax.tick_params(axis="x",labelsize=8)
            ax.grid(axis="y",which="major",alpha=.16,linewidth=.6)
            ax.set_axisbelow(True)
        # Common legend, outside axes, no overlap with data.
        handles,labels=axes[0,0].get_legend_handles_labels()
        fig.legend(handles,labels,loc="outside upper center",ncol=5,fontsize=8,frameon=False)
        for ext in ("pdf","png","svg"):
            fig.savefig(OUT/f"timing_{M}.{ext}",dpi=240)
        plt.close(fig)

def report(rows,selected,comparisons):
    parts=[]
    for M in MS:
        rr=[r for r in rows if r["M"]==M and r["protocol"]=="strict"]
        counts=", ".join(f"{label} {sum(r['status']=='ok' for r in rr if r['method']==m)}/30" for m,label in zip(METHODS,LABELS))
        parts.append(f"For $M={M}$, {sum(r['attempted'] for r in rr):,} of {sum(r['planned'] for r in rr):,} scheduled scores are attempted and {sum(r['completed'] for r in rr):,} are completed. Validated searches: {counts}.")
        rel=[r for r in rows if r["M"]==M and r["protocol"]=="relaxed"]
        parts.append(f"With the separate $10^{{-6}}$ cutoff, banded searches validate {sum(r['status']=='ok' for r in rel)}/30.")
        for c in CRITERIA:
            right=goodmedian(rows,M,512,c,"Right");dense=goodmedian(rows,M,512,c,"Naive")
            full=goodmedian(rows,M,512,c,"SVD")
            if right and dense and full:
                parts.append(f"At $n=512$, $M={M}$, {c.upper()} median times for right-only SVD, two-sided SVD and dense inversion are {right:.2f}, {full:.2f} and {dense:.2f} ms, respectively (dense/right-only ratio {dense/right:.2f}).")
    for c in CRITERIA:
        words=[]
        for m,label in zip(METHODS,LABELS):
            a=goodmedian(rows,100,512,c,m);z=goodmedian(rows,400,512,c,m)
            if a and z:words.append(f"{label} {z/a:.2f}")
        if words:parts.append(f"At $n=512$, the $M=400$ to $M=100$ ratios of complete median {c.upper()} time are "+", ".join(words)+".")
    for c in CRITERIA:
        q=[r for r in comparisons if r["criterion"]==c]
        parts.append(f"Across the 15 paired series for {c.upper()}, the median absolute change in selected smoothness is {np.median([r['abs_s_change'] for r in q]):.4f} and the median relative change in the selected fit is {np.median([r['relative_fit_change'] for r in q]):.4f}.")
    put("findings.tex"," ".join(parts))
    ratios=[]
    for M in MS:
        for c in CRITERIA:
            a=goodmedian(rows,M,512,c,"Right");z=goodmedian(rows,M,512,c,"Naive")
            if a and z:ratios.append(z/a)
    if len(ratios)==4:
        put("abstract_result.tex",f"In matched 100- and 400-candidate timing studies at sample size 512, right-only singular value decomposition reduces median elapsed time by factors of {min(ratios):.1f}--{max(ratios):.1f} relative to explicit dense inversion, excluding shared smoothness-inversion costs.")
    else:
        put("abstract_result.tex","Matched 100- and 400-candidate timing studies compare five backends, separating complete searches from numerical terminations and excluding shared smoothness-inversion costs.")
    env=f"The runs use {platform.system()} build {platform.version()}, Python {platform.python_version()}, NumPy {np.__version__}, SciPy {scipy.__version__} and one BLAS thread."
    put("environment.tex",env)

def verify():
    man=json.loads((OUT/"manifest.json").read_text())
    for name,digest in man["hashes"].items():
        data=(OUT/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==digest or hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest()==digest,name
    with (OUT/"raw_timings.csv").open(newline="") as f:rows=list(csv.DictReader(f))
    assert len(rows)==360
    keys={(r["M"],r["n"],r["seed"],r["criterion"],r["method"],r["protocol"]) for r in rows}
    assert len(keys)==360
    for M in MS:
        rr=[r for r in rows if int(r["M"])==M]
        assert sum(r["protocol"]=="strict" for r in rr)==150
        assert sum(r["protocol"]=="relaxed" for r in rr)==30
        assert sum(int(r["planned"]) for r in rr)==180*M
        assert all(r["status"]=="ok" for r in rr if r["method"]=="SVD")
    with (OUT/"grid_comparisons.csv").open(newline="") as f:assert len(list(csv.DictReader(f)))==30
    print("Experiment014 hashes and 360 search records verified.",flush=True)

def main():
    e.verify()
    OUT.mkdir(exist_ok=False)
    old.prepare,old.score,old.fit=b.prepare,b.score,b.fit
    rows=[];traces=[];maps=[];points=[];selected=[];fits={}
    with threadpool_limits(limits=1):
        old.exact_checks()
        _,_,y=old.data(16,101)
        for m in METHODS:
            p=b.prepare(16,e.D,y,m)
            for c in CRITERIA:b.score(p,y,1.,c,m)
        for n in NS:
            for M in MS:
                e.M=M;e.TARGET=np.arange(1,M+1,dtype=float)/(M+1)
                penalties=None
                for rep in range(1,4):
                    pp,rec,pts=e.map_grid(n,rep)
                    if penalties is None:penalties=pp
                    else:np.testing.assert_allclose(pp,penalties,rtol=1e-12,atol=0)
                    maps.append(dict(M=M,**rec));points.extend(dict(M=M,**pt) for pt in pts)
                for seed in SEEDS:
                    x,f,y=old.data(n,seed)
                    for c in CRITERIA:
                        shift=(seed+(c=="gcv")+(M==400))%len(METHODS)
                        order=METHODS[shift:]+METHODS[:shift]
                        results={m:e.search(n,seed,c,m,penalties,y,"smoothness",STRICT) for m in order}
                        extra=e.search(n,seed,c,"Banded",penalties,y,"smoothness",RELAXED)
                        for protocol,result in [("strict",results[m]) for m in METHODS]+[("relaxed",extra)]:
                            e.compare(result,results["SVD"])
                            row,_,fit,trace=result
                            rows.append(dict(M=M,protocol=protocol,**row))
                            traces.extend(dict(M=M,protocol=protocol,n=n,seed=seed,criterion=c,method=row["method"],**t) for t in trace)
                            if row["method"]=="SVD":
                                idx=row["best_index"];s=float(e.TARGET[idx-1])
                                fits[M,n,seed,c]=(s,fit.copy(),row["best_score"])
                                selected.append(dict(M=M,n=n,seed=seed,criterion=c,s=s,score=row["best_score"],signal_rmse=float(np.sqrt(np.mean((fit-f)**2)))))
                write("raw_timings.csv",rows);write("candidate_scores.csv",traces)
                write("inverse_timings.csv",maps);write("inverse_points.csv",points)
                print(f"n={n}, M={M}: {len(rows)} records",flush=True)
        pools=threadpool_info()
    comparisons=[]
    for n in NS:
        for seed in SEEDS:
            for c in CRITERIA:
                a,f1,v1=fits[100,n,seed,c];z,f2,v2=fits[400,n,seed,c]
                comparisons.append(dict(n=n,seed=seed,criterion=c,s100=a,s400=z,abs_s_change=abs(z-a),
                    score100=v1,score400=v2,relative_fit_change=float(np.linalg.norm(f2-f1)/max(1.,np.linalg.norm(f1)))))
    write("selected.csv",selected);write("grid_comparisons.csv",comparisons)
    assert len(rows)==360 and len(points)==7500 and len(comparisons)==30
    render(rows);report(rows,selected,comparisons)
    put("manifest.json",json.dumps(dict(experiment="Experiment014",source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        runner=os.environ.get("RUNNER_NAME",platform.node()),platform=platform.platform(),processor=platform.processor(),
        python=sys.version,numpy=np.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__,threadpools=pools,
        sample_sizes=NS,grid_sizes=MS,d=e.D,seeds=SEEDS,strict_cutoff=STRICT,relaxed_cutoff=RELAXED,parity_tolerance=old.TOL,
        searches=len(rows),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()}),indent=2))
    verify()

if __name__=="__main__":
    if "--verify-only" in sys.argv:verify()
    else:main()
