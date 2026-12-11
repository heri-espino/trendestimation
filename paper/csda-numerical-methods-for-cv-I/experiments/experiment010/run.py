"""Matched fixed-grid backend experiment, with separate inverse-map timing.
Historical experiments are not modified. Tolerance sensitivity is Banded-only.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,os,platform,re,subprocess,sys
from pathlib import Path
from time import perf_counter
import numpy as np
import scipy
from scipy.linalg import svdvals
from scipy.optimize import brentq
from scipy.special import expit,logit
from threadpoolctl import threadpool_limits,threadpool_info

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"outputs"
sys.path.insert(0,str(HERE.parent/"experiment005"))
sys.path.insert(0,str(ROOT/"src"))
import run as old
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator,ScalarFormatter

NS=(64,128,256,512)
D=3
M=100
SEEDS=(101,102,103)
METHODS=("SVD","Right","Gram","Banded")
CRITERIA=("cv","gcv")
TOLS=(1e-7,1e-6,1e-3,1e-2)
TARGET=np.arange(1,M+1,dtype=float)/(M+1)
STRICT=TOLS[0]
LABELS=("SVD","Right-only","Gram","Banded")

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def write(name,rows):
    assert rows
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def put(name,s):(OUT/name).write_bytes((s.rstrip()+"\n").encode("utf-8"))
def med(v):return float(np.median(v))
def sci(v):
    a,b=f"{float(v):.3e}".split("e")
    return a+r"\times10^{"+str(int(b))+"}"

def map_grid(n,repeat):
    t0=perf_counter()
    rho=svdvals(old.difference_matrix(n,D),check_finite=False)**2
    assert len(rho)==n-D and np.all(rho>0)
    lr=np.log(rho);t1=perf_counter()
    vals=[];points=[]
    for j,s in enumerate(TARGET,1):
        start=perf_counter();calls=0
        def f(u):
            nonlocal calls
            calls+=1
            return float(np.mean(expit(u+lr))-s)
        # Bounds from the smallest/largest positive spectral values, padded.
        lo=float(logit(s)-lr.max()-2)
        hi=float(logit(s)-lr.min()+2)
        u=brentq(f,lo,hi,xtol=1e-12,rtol=1e-14)
        lam=float(np.exp(u));recovered=float(np.mean(expit(np.log(lam)+lr)))
        vals.append(lam)
        points.append(dict(n=n,repeat=repeat,index=j,s_target=s,lambda_=lam,
                           s_recovered=recovered,abs_s_error=abs(s-recovered),
                           root_calls=calls,inverse_ms=1000*(perf_counter()-start)))
    t2=perf_counter()
    assert np.all(np.diff(vals)>0) and max(p["abs_s_error"] for p in points)<1e-10
    return np.array(vals),dict(n=n,repeat=repeat,spectrum_ms=1000*(t1-t0),
        inverse_ms=1000*(t2-t1),total_map_ms=1000*(t2-t0),
        max_abs_s_error=max(p["abs_s_error"] for p in points),
        root_calls=sum(p["root_calls"] for p in points),lambda_min=vals[0],lambda_max=vals[-1]),points

def search(n,seed,c,m,penalties,y,grid_name,tol):
    row=dict(grid=grid_name,n=n,d=D,seed=seed,criterion=c,method=m,kkt_tolerance=tol if m=="Banded" else "",
             status="failed",planned=M,attempted=0,completed=0,setup_ms="",first_ms="",scoring_ms="",
             fit_ms="",total_ms="",elapsed_until_failure_ms="",failure_stage="",failure_index="",
             failure_lambda="",failure_s="",failure_kkt="",max_kkt="",best_index="",best_lambda="",
             best_score="",prefix_score_error="",fit_error="",same_minimum="",error="")
    scores=[];trace=[];fit=None;kkt=[];stage="setup";start=perf_counter()
    try:
        p=old.prepare(n,D,y,m);t1=perf_counter()
        row["setup_ms"]=1000*(t1-start)
        stage="score"
        for i,l in enumerate(penalties,1):
            row["attempted"]=i
            try:
                if m=="Banded":
                    info=p.fit_stats(y,float(l),0.,c,kkt_tolerance=tol)
                    value=float(info["score"]);err=float(info["backward_error"]);kkt.append(err)
                else:
                    value=old.score(p,y,float(l),c,m);err=""
                if not np.isfinite(value):raise ArithmeticError("Nonfinite score")
            except Exception as exc:
                match=re.search(r"backward_error=([0-9.eE+-]+)",str(exc))
                err=float(match.group(1)) if match else ""
                if err!="":kkt.append(err)
                row.update(failure_index=i,failure_lambda=float(l),failure_kkt=err,
                           failure_s=float(TARGET[i-1]) if grid_name=="smoothness" else "")
                trace.append(dict(index=i,lambda_=float(l),score="",kkt=err,status="failed",error=str(exc)))
                raise
            scores.append(value);row["completed"]=len(scores)
            trace.append(dict(index=i,lambda_=float(l),score=value,kkt=err,status="ok",error=""))
            if i==1:row["first_ms"]=1000*(perf_counter()-start)
        t2=perf_counter();row["scoring_ms"]=1000*(t2-t1);stage="fit"
        i=int(np.argmin(scores));fit=old.fit(p,y,float(penalties[i]),m)
        if not np.all(np.isfinite(fit)):raise ArithmeticError("Nonfinite selected fit")
        t3=perf_counter()
        row.update(status="computed",fit_ms=1000*(t3-t2),total_ms=1000*(t3-start),
                   best_index=i+1,best_lambda=float(penalties[i]),best_score=float(scores[i]))
    except Exception as exc:
        row.update(failure_stage=stage,error=str(exc),elapsed_until_failure_ms=1000*(perf_counter()-start))
    if kkt:row["max_kkt"]=max(kkt)
    return row,np.asarray(scores),fit,trace

def compare(result,reference):
    r,v,f,_=result;rr,rv,rf,_=reference
    if rr["status"] not in ("computed","ok") or len(rv)!=M:
        raise RuntimeError("SVD reference incomplete")
    if len(v):r["prefix_score_error"]=float(np.max(np.abs(v-rv[:len(v)])/np.maximum(1.,np.abs(rv[:len(v)]))))
    if r["status"]=="computed":
        assert len(v)==M and f is not None and rf is not None
        r["same_minimum"]=int(r["best_index"]==rr["best_index"])
        # Compare selected fit at the identical penalty by requiring same minimum.
        r["fit_error"]=float(np.linalg.norm(f-rf)/max(1.,np.linalg.norm(rf)))
        r["status"]="ok" if r["prefix_score_error"]<=old.TOL and r["fit_error"]<=old.TOL and r["same_minimum"] else "parity_failed"

def run():
    raw=[];traces=[];mapping=[];points=[]
    old.exact_checks()
    # Confirm configurable strict threshold preserves the original default behavior.
    p=old.BandedTrace(16,D);_,_,y=old.data(16,101)
    for c in CRITERIA:
        a=p.fit_stats(y,1.,0.,c)
        z=p.fit_stats(y,1.,0.,c,kkt_tolerance=STRICT)
        assert a["score"]==z["score"] and a["backward_error"]==z["backward_error"]
    with threadpool_limits(limits=1):
        for n in NS:
            lam=None
            for repeat in range(1,4):
                candidate,record,pts=map_grid(n,repeat)
                if lam is None:lam=candidate
                else:np.testing.assert_allclose(candidate,lam,rtol=1e-12,atol=0)
                mapping.append(record);points.extend(pts)
            for grid,penalties in (("smoothness",lam),("loglambda",old.grid(n,D,M))):
                for seed in SEEDS:
                    _,_,y=old.data(n,seed)
                    for c in CRITERIA:
                        shift=(seed+(c=="gcv"))%4
                        ordered=METHODS[shift:]+METHODS[:shift]
                        results={m:search(n,seed,c,m,penalties,y,grid,STRICT) for m in ordered}
                        reference=results["SVD"]
                        results_list=[results[m] for m in METHODS]
                        # Rotate relaxed cutoff order to reduce systematic timing-order bias.
                        loose=TOLS[1:];k=(seed+(c=="gcv"))%len(loose)
                        results_list.extend(search(n,seed,c,"Banded",penalties,y,grid,t) for t in loose[k:]+loose[:k])
                        for result in results_list:
                            compare(result,reference)
                            row,_,_,trace=result;raw.append(row)
                            for t in trace:
                                traces.append(dict(grid=grid,n=n,seed=seed,criterion=c,method=row["method"],
                                                   kkt_tolerance=row["kkt_tolerance"],**t))
                write("raw_timings.csv",raw);write("candidate_scores.csv",traces)
                print(f"Completed {grid}, n={n}: {len(raw)} searches",flush=True)
        pools=threadpool_info()
    write("inverse_timings.csv",mapping);write("inverse_points.csv",points)
    assert len(raw)==336 and len(mapping)==12 and len(points)==1200
    assert all(r["status"]=="ok" for r in raw if r["method"]=="SVD")
    render(raw,mapping)
    manifest=dict(experiment="Experiment010",source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                  runner=os.environ.get("RUNNER_NAME",platform.node()),platform=platform.platform(),
                  python=sys.version,numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,
                  sample_sizes=NS,grid_size=M,smoothness_targets="j/101, j=1..100",
                  grids=["smoothness","loglambda"],kkt_tolerances=TOLS,parity_tolerance=old.TOL,
                  searches=len(raw),hashes={p.name:digest(p) for p in OUT.iterdir() if p.is_file() and p.name!="manifest.json"})
    put("manifest.json",json.dumps(manifest,indent=2))

def primary(rows,grid="smoothness"):
    return [r for r in rows if r["grid"]==grid and (r["method"]!="Banded" or float(r["kkt_tolerance"])==STRICT)]
def elapsed(r):
    return float(r["total_ms"]) if r["total_ms"]!="" else float(r["elapsed_until_failure_ms"])
def mark(r):
    return "*" if r["total_ms"]=="" else ("dagger" if r["status"]!="ok" else "")
def groups(rows,n,c,m):
    return [r for r in rows if int(r["n"])==n and r["criterion"]==c and r["method"]==m]
def fmt_group(g):
    # Do not pool partial and complete searches, or valid and invalid completed runs.
    parts=[]
    for flag in ("","*","dagger"):
        sub=[r for r in g if mark(r)==flag]
        if not sub:continue
        v=med([elapsed(r) for r in sub]);first=[float(r["first_ms"]) for r in sub if r["first_ms"]!=""]
        label=f"{v:.2f} ("+(f"{med(first):.2f}" if first else "--")+")"
        if flag:label+=r"$^{"+(r"\dagger" if flag=="dagger" else "*")+"}$"
        if len(sub)!=len(g):label+=f" [{len(sub)}/{len(g)}]"
        parts.append(label)
    return "; ".join(parts)

def render(rows,mapping):
    base=primary(rows)
    assert len(base)==96
    lines=[r"\begin{table*}[t]",r"\centering\small",
        r"\caption{Median elapsed time (first-score latency) in ms for 100 common smoothness-derived penalties. Three realizations per cell.}",
        r"\label{tab:matched-timing}",r"\begin{tabular}{@{}rrllll@{}}",r"\toprule",
        r"$n$ & Criterion & SVD & Right-only & Gram & Banded\\",r"\midrule"]
    for n in NS:
        for c in CRITERIA:
            lines.append(" & ".join([str(n),c.upper()]+[fmt_group(groups(base,n,c,m)) for m in METHODS])+r"\\")
    lines += [r"\bottomrule",r"\end{tabular}",r"\par\smallskip",r"\begin{minipage}{.98\textwidth}\footnotesize",
        r"$^{*}$ Time to termination; $^{\dagger}$ completed but failed numerical parity. Shared inverse-map cost is excluded and reported separately. First-score latency includes backend preparation.",
        r"\end{minipage}",r"\end{table*}"]
    put("timing_table.tex","\n".join(lines))
    stats=[]
    for grid in ("smoothness","loglambda"):
        for tol in TOLS:
            g=[r for r in rows if r["grid"]==grid and r["method"]=="Banded" and float(r["kkt_tolerance"])==tol]
            assert len(g)==24
            errs=[float(r["max_kkt"]) for r in g if r["max_kkt"]!=""]
            pe=[float(r["prefix_score_error"]) for r in g if r["prefix_score_error"]!=""]
            fe=[float(r["fit_error"]) for r in g if r["fit_error"]!=""]
            stats.append(dict(grid=grid,tolerance=tol,searches=len(g),
                completed=sum(r["total_ms"]!="" for r in g),valid=sum(r["status"]=="ok" for r in g),
                completed_scores=sum(int(r["completed"]) for r in g),
                max_kkt=max(errs,default=0.),max_prefix_score_error=max(pe,default=0.),
                max_fit_error=max(fe,default=0.)))
    write("tolerance_summary.csv",stats)
    parts=[f"The primary grid schedules 96 searches and 9,600 candidate evaluations. "
           f"{sum(r['attempted'] if isinstance(r['attempted'],int) else int(r['attempted']) for r in base):,} scores are attempted and {sum(int(r['completed']) for r in base):,} completed. "
           f"Validated searches (out of 24 per backend) are "+", ".join(f"{label} {sum(r['status']=='ok' for r in base if r['method']==m)}" for m,label in zip(METHODS,LABELS))+"."]
    failures=[r for r in base if r["failure_kkt"]!=""]
    if failures:
        vals=[float(r["failure_kkt"]) for r in failures]
        parts.append("The scaled KKT residual at termination ranges from $"+sci(min(vals))+"$ to $"+sci(max(vals))+"$.")
        for n in NS:
            q=[int(r["failure_index"]) for r in failures if int(r["n"])==n]
            if q:parts.append(f"At $n={n}$, KKT termination occurs at candidate "+(str(q[0]) if min(q)==max(q) else f"{min(q)}--{max(q)}")+".")
    parts.append("The 100 inversions take median times of "+", ".join(f"{med([float(r['inverse_ms']) for r in mapping if int(r['n'])==n]):.2f}" for n in NS)
                 +" ms for the four sizes in increasing order; singular-value preparation takes "+
                 ", ".join(f"{med([float(r['spectrum_ms']) for r in mapping if int(r['n'])==n]):.2f}" for n in NS)
                 +" ms, respectively. The largest absolute smoothness recovery error is $"+sci(max(float(r["max_abs_s_error"]) for r in mapping))+"$.")
    parts.append("For Banded, the sensitivity cutoffs $10^{-7},10^{-6},10^{-3},10^{-2}$ give "+
                 ", ".join(f"{r['completed']}/{r['valid']}" for r in stats if r["grid"]=="smoothness")+
                 " completed/validated searches (out of 24 at each cutoff). The largest observed scaled residual under the loosest cutoff is $"+
                 sci(next(r["max_kkt"] for r in stats if r["grid"]=="smoothness" and r["tolerance"]==TOLS[-1]))+
                 "$. Independent score and fit parity tolerances are unchanged. The additional log-penalty sensitivity results are archived.")
    put("findings.tex"," ".join(parts))
    old.style()
    fig,axes=plt.subplots(2,2,figsize=(7.15,4.6),layout="constrained")
    for ax,(c,key) in zip(axes.flat,[(c,k) for k in ("first_ms","elapsed") for c in CRITERIA]):
        for m,label,color in zip(METHODS,LABELS,old.COLORS):
            x=[];v=[];partial=[];invalid=[]
            for n in NS:
                g=groups(base,n,c,m)
                if key=="first_ms":
                    a=[float(r[key]) for r in g if r[key]!=""]
                    x.append(n);v.append(med(a) if a else np.nan)
                    partial.append(np.nan);invalid.append(np.nan)
                else:
                    good=[elapsed(r) for r in g if mark(r)==""]
                    bad=[elapsed(r) for r in g if mark(r)=="*"]
                    wrong=[elapsed(r) for r in g if mark(r)=="dagger"]
                    x.append(n);v.append(med(good) if good else np.nan)
                    partial.append(med(bad) if bad else np.nan);invalid.append(med(wrong) if wrong else np.nan)
            ax.plot(x,v,marker="o",color=color,label=label)
            ax.plot(x,partial,linestyle="--",marker="*",markersize=8,color=color)
            ax.plot(x,invalid,linestyle=":",marker="x",color=color)
        ax.set(xscale="log",yscale="log",xticks=NS,xlabel="$n$",ylabel="Time (ms)",
               title=c.upper()+(" first score" if key=="first_ms" else " total elapsed"))
        ax.xaxis.set_minor_locator(NullLocator());ax.xaxis.set_major_formatter(ScalarFormatter())
        ax.grid(alpha=.18)
    axes[0,0].legend(fontsize=7,frameon=False)
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"timing.{ext}",dpi=220)
    plt.close(fig)

def verify():
    manifest=json.loads((OUT/"manifest.json").read_text(encoding="utf-8"))
    assert manifest["searches"]==336 and len(read(OUT/"raw_timings.csv"))==336
    for name,hash_ in manifest["hashes"].items():
        if digest(OUT/name)!=hash_:raise RuntimeError(f"Experiment010 hash mismatch: {name}")
    print("Verified Experiment010 frozen outputs",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--verify-only",action="store_true");args=p.parse_args()
    OUT.mkdir(exist_ok=True)
    if args.verify_only:verify()
    else:
        if (OUT/"manifest.json").exists():raise RuntimeError("Frozen experiment exists; use --verify-only")
        with threadpool_limits(limits=1):run()
        verify()
