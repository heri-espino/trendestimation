"""Publication extension of Experiment010: five paired backends and dense inversion.
Preserve the Experiment010/011 archives and the earlier local Experiment012 pilot.
"""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os, platform, subprocess, sys
from pathlib import Path
from time import perf_counter
import numpy as np
import scipy
from scipy.linalg import inv, svdvals
from scipy.optimize import brentq
from scipy.special import expit, logit
from threadpoolctl import threadpool_limits, threadpool_info
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"publication"
spec=importlib.util.spec_from_file_location("exp010",HERE.parent/"experiment010"/"run.py")
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
old=e.old
METHODS=("SVD","Right","Gram","Banded","Naive")
LABELS=("SVD","Right-only","Gram","Banded","Naive dense")
COLORS=(*old.COLORS,"#555555")
original_prepare,original_score,original_fit=old.prepare,old.score,old.fit

def prepare(n,d,y,m):
    if m!="Naive":return original_prepare(n,d,y,m)
    D=old.difference_matrix(n,d)
    return np.eye(n),D.T@D

def smoother(p,lam):
    eye,Q=p
    return inv(eye+lam*Q,check_finite=False)

def score(p,y,lam,c,m):
    if m!="Naive":return original_score(p,y,lam,c,m)
    H=smoother(p,lam);resid=y-H@y
    if c=="cv":
        a=1-np.diag(H)
        if np.any(a<=0):raise ArithmeticError("Nonpositive leverage complement")
        return float(np.mean((resid/a)**2))
    a=1-np.trace(H)/len(y)
    if a<=0:raise ArithmeticError("Nonpositive mean leverage complement")
    return float(np.mean(resid**2)/a**2)

def fit(p,y,lam,m):
    return smoother(p,lam)@y if m=="Naive" else original_fit(p,y,lam,m)

def write(name,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def put(name,txt):
    (OUT/name).write_text(txt+"\n",encoding="utf-8")

def mapping(n,rep,method,lr):
    # Matched spectral brackets are shared setup, excluded from dense/spectral
    # root timings but recorded separately. Dense computes its own Gram once.
    t=perf_counter()
    if method=="Naive":
        p=prepare(n,e.D,None,"Naive")
        evaluate=lambda u:float((n-np.trace(smoother(p,np.exp(u))))/(n-e.D))
    else:
        evaluate=lambda u:float(np.mean(expit(u+lr)))
    setup=1000*(perf_counter()-t)
    points=[];start=perf_counter()
    for j,s in enumerate(e.TARGET,1):
        lo=float(logit(s)-lr.max()-2);hi=float(logit(s)-lr.min()+2)
        count=0;t=perf_counter()
        def f(u):
            nonlocal count
            count+=1
            return evaluate(u)-s
        point=dict(n=n,repeat=rep,method=method,index=j,s_target=s,lambda_="",calls=0,
                   inverse_ms="",reference_error="",status="failed",error="")
        try:
            u=brentq(f,lo,hi,xtol=1e-12,rtol=1e-14)
            # Check spectral recovery outside the timed root solve.
            point.update(lambda_=float(np.exp(u)),status="returned")
        except Exception as exc:point["error"]=str(exc)
        point.update(calls=count,inverse_ms=1000*(perf_counter()-t))
        points.append(point)
    elapsed=1000*(perf_counter()-start)
    for p in points:
        if p["status"]=="returned":
            err=abs(float(np.mean(expit(np.log(p["lambda_"])+lr)))-p["s_target"])
            p.update(reference_error=err,status="ok" if err<=1e-8 else "parity_failed")
    return dict(n=n,repeat=rep,method=method,setup_ms=setup,inverse_ms=elapsed,total_ms=setup+elapsed,
                valid=sum(p["status"]=="ok" for p in points),returned=sum(p["lambda_"]!="" for p in points),
                max_error=max((p["reference_error"] for p in points if p["reference_error"]!=""),default=0)),points

def render(rows,maps):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullLocator,ScalarFormatter
    old.style()
    lines=[r"\begin{table*}[t]",r"\centering\scriptsize",r"\setlength{\tabcolsep}{3pt}",
           r"\caption{Median elapsed time (first-score latency) in ms for 100 common smoothness-derived penalties, Experiment012. Three realizations per cell.}",
           r"\label{tab:matched-timing}",r"\begin{tabular}{@{}rrlllll@{}}",r"\toprule",
           r"$n$ & Score & SVD & Right-only & Gram & Banded & Naive dense\\",r"\midrule"]
    for n in e.NS:
        for c in e.CRITERIA:
            lines.append(" & ".join([str(n),c.upper()]+[e.fmt_group(e.groups(rows,n,c,m)) for m in METHODS])+r"\\")
    lines += [r"\bottomrule",r"\end{tabular}",r"\par\smallskip",
              r"\begin{minipage}{.98\textwidth}\footnotesize",
              r"$^{*}$ Time to termination; $^{\dagger}$ completed but failed numerical parity. Shared inverse-map cost excluded. First-score latency includes preparation.",
              r"\end{minipage}",r"\end{table*}"]
    put("timing_table.tex","\n".join(lines))
    fig,axes=plt.subplots(2,2,figsize=(7.15,4.9),layout="constrained")
    for ax,(c,key) in zip(axes.flat,[(c,k) for k in ("first_ms","elapsed") for c in e.CRITERIA]):
        for m,label,color in zip(METHODS,LABELS,COLORS):
            vals={flag:[] for flag in ("","*","dagger")}
            for n in e.NS:
                g=e.groups(rows,n,c,m)
                for flag in vals:
                    a=([float(r[key]) for r in g if r[key]!=""] if flag=="" else []) if key=="first_ms" else [e.elapsed(r) for r in g if e.mark(r)==flag]
                    vals[flag].append(e.med(a) if a else np.nan)
            for flag,marker,ls in (("","o","-"),("*","*","--"),("dagger","x",":")):
                ax.plot(e.NS,vals[flag],marker=marker,ls=ls,color=color,label=label if flag=="" else None)
        ax.set(xscale="log",yscale="log",xticks=e.NS,xlabel="$n$",ylabel="Time (ms)",
               title=c.upper()+(" first score" if key=="first_ms" else " total elapsed"))
        ax.xaxis.set_minor_locator(NullLocator());ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.grid(alpha=.18)
    axes[0,0].legend(fontsize=6,frameon=False)
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"timing.{ext}",dpi=220)
    plt.close(fig)
    lines=[r"\begin{table*}[t]",r"\centering\small",
           r"\caption{Median time (ms) for 100 attempted smoothness inversions and shared spectral-bracket preparation; three repetitions. Valid targets per repeat in brackets (range).}",
           r"\label{tab:dense-inverse-map}",r"\begin{tabular}{@{}rrrr@{}}",r"\toprule",
           r"$n$ & Shared spectrum & Spectral & Naive dense\\",r"\midrule"]
    for n in e.NS:
        g=[r for r in maps if r["n"]==n]
        vals=[]
        for m in ("Spectral","Naive"):
            q=[r for r in g if r["method"]==m]
            valid=[r["valid"] for r in q]
            vals.append(f"{e.med([r['total_ms'] for r in q]):.2f} [{min(valid)}--{max(valid)}]")
        lines.append(" & ".join([str(n),f"{e.med([r['shared_ms'] for r in g]):.2f}",*vals])+r"\\")
    lines += [r"\bottomrule",r"\end{tabular}",r"\end{table*}"]
    put("mapping_table.tex","\n".join(lines))
    fig,ax=plt.subplots(figsize=(3.45,2.6),layout="constrained")
    for m,color in (("Spectral",COLORS[0]),("Naive",COLORS[-1])):
        for complete,marker,ls in ((True,"o","-"),(False,"*","--")):
            a=[]
            for n in e.NS:
                q=[r["total_ms"] for r in maps if r["n"]==n and r["method"]==m and (r["valid"]==100)==complete]
                a.append(e.med(q) if q else np.nan)
            ax.plot(e.NS,a,marker=marker,ls=ls,color=color,label=m if complete else None)
    ax.set(xscale="log",yscale="log",xticks=e.NS,xlabel="$n$",ylabel="Time (ms)")
    ax.xaxis.set_minor_locator(NullLocator());ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.legend(frameon=False,fontsize=8)
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"mapping.{ext}",dpi=220)
    plt.close(fig)
    valid=", ".join(f"{l} {sum(r['status']=='ok' for r in rows if r['method']==m)}/24" for m,l in zip(METHODS,LABELS))
    naive=[r for r in rows if r["method"]=="Naive"]
    map_counts=", ".join(f"{m} {sum(r['valid'] for r in maps if r['method']==m)}/1200" for m in ("Spectral","Naive"))
    put("findings.tex",f"Experiment012 schedules 120 searches and 12,000 scores. "
        f"{sum(r['attempted'] for r in rows):,} scores are attempted and {sum(r['completed'] for r in rows):,} completed. Validated searches: {valid}. "
        f"The separate inverse-map comparison validates {map_counts} targets under the shared bracket. "
        f"The maximum spectral-reference smoothness error among returned dense roots is ${e.sci(max(r['max_error'] for r in maps if r['method']=='Naive'))}$. "
        "Neither the dense nor the structured implementation is a universal runtime bound.")

def main():
    e.verify() # Verify archived inputs; never rerun the old campaigns.
    OUT.mkdir(exist_ok=False)
    old.prepare,old.score,old.fit=prepare,score,fit
    rows=[];traces=[];maps=[];points=[]
    with threadpool_limits(limits=1):
        old.exact_checks()
        _,_,y=old.data(16,101)
        for m in METHODS:
            p=prepare(16,e.D,y,m)
            for c in e.CRITERIA:score(p,y,1.,c,m)
        for n in e.NS:
            penalties,_,_=e.map_grid(n,1)
            # Repeat shared setup and paired map attempts, not the older experiments.
            for rep in range(1,4):
                t=perf_counter();lr=np.log(svdvals(old.difference_matrix(n,e.D),check_finite=False)**2)
                shared=1000*(perf_counter()-t)
                for m in (("Spectral","Naive") if rep%2 else ("Naive","Spectral")):
                    rec,pts=mapping(n,rep,m,lr);rec["shared_ms"]=shared;maps.append(rec);points.extend(pts)
            for seed in e.SEEDS:
                _,_,y=old.data(n,seed)
                for c in e.CRITERIA:
                    shift=(seed+(c=="gcv"))%len(METHODS)
                    ordered=METHODS[shift:]+METHODS[:shift]
                    results={m:e.search(n,seed,c,m,penalties,y,"smoothness",e.STRICT) for m in ordered}
                    for m in METHODS:
                        result=results[m];e.compare(result,results["SVD"]);row,_,_,trace=result;rows.append(row)
                        traces.extend(dict(n=n,seed=seed,criterion=c,method=m,**t) for t in trace)
            write("raw_timings.csv",rows);write("candidate_scores.csv",traces)
            write("inverse_timings.csv",maps);write("inverse_points.csv",points)
            print(f"n={n}: {len(rows)} searches archived",flush=True)
        pools=threadpool_info()
    assert len(rows)==120 and len(points)==2400
    assert all(r["status"]=="ok" for r in rows if r["method"]=="SVD")
    render(rows,maps)
    put("manifest.json",json.dumps(dict(experiment="Experiment012 publication",source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        runner=os.environ.get("RUNNER_NAME",platform.node()),platform=platform.platform(),python=sys.version,numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,
        searches=len(rows),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()}),indent=2))

if __name__=="__main__":main()
