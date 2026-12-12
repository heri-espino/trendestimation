"""Experiment009: matched adaptive finite-interval CV/GCV searches."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os, platform, re, subprocess, sys
from pathlib import Path
from time import perf_counter
import numpy as np
import scipy
from scipy.optimize import minimize_scalar
from scipy.special import expit
from threadpoolctl import threadpool_limits, threadpool_info

HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
ROOT=HERE.parents[3]
spec=importlib.util.spec_from_file_location("csda_exp008",HERE.parent/"experiment008"/"run.py")
e8=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=e8
spec.loader.exec_module(e8)
e6,old,D=e8.exp6,e8.old,e8.D
from trendestimation.criteria import _refine_root
NS=(64,128,256,512)
SEEDS=old.SEEDS
METHODS=old.METHODS
OPTIMIZERS=("Brent-bounded","Newton")
SCAN=20
FD_H=1e-3
TOL=old.TOL

def write(name, rows):
    e8.write_csv(OUT/name,rows)

def spectral_derivatives(p,t,c):
    rho,V,B,z=p
    a=expit(-t-np.log(rho))
    w=expit(t+np.log(rho))
    dw=w*a
    ddw=dw*(a-w)
    if c=="cv":
        e,de,dde=(V@(v*z) for v in (w,dw,ddw))
        b,db,ddb=(B@v for v in (w,dw,ddw))
        scale=1/len(e)
    else:
        e,de,dde=(v*z for v in (w,dw,ddw))
        b,db,ddb=(v.sum() for v in (w,dw,ddw))
        scale=V.shape[0]
    q=e/b
    dq=(de-q*db)/b
    ddq=(dde-q*ddb-2*dq*db)/b
    return float(2*scale*np.dot(q,dq)),float(2*scale*(np.dot(dq,dq)+np.dot(q,ddq)))

def check_derivatives():
    _,_,y=old.data(16,99)
    p=old.prepare(16,D,y,"Right")
    for c in ("cv","gcv"):
        for t in (-5.,0.,4.):
            f=lambda x:old.score(p,y,np.exp(x),c,"Right")
            h=1e-3
            g,H=spectral_derivatives(p,t,c)
            np.testing.assert_allclose(g,(f(t+h)-f(t-h))/(2*h),rtol=2e-5,atol=2e-7)
            np.testing.assert_allclose(H,(f(t+h)-2*f(t)+f(t-h))/h**2,rtol=2e-4,atol=2e-6)

def run_case(n,seed,c,m,opt,y):
    grid=np.log(old.grid(n,D,SCAN))
    lo,hi=float(grid[0]),float(grid[-1])
    rec=dict(n=n,d=D,seed=seed,criterion=c,backend=m,optimizer=opt,
        derivative="analytic-spectral" if opt=="Newton" and m!="Banded" else
        "finite-difference" if opt=="Newton" else "none",
        scan_points=SCAN,status="failed",setup_ms="",first_ms="",search_ms="",fit_ms="",
        total_ms="",elapsed_ms="",score_attempts=0,score_completed=0,score_failed=0,
        derivative_evaluations=0,basins=0,fallbacks=0,refinement_failures=0,
        selected_lambda="",selected_score="",reference_score="",gap_pct="",
        selected_score_error="",fit_error="",selected_boundary="",error="")
    cache={};dcache={};records=[]
    start=perf_counter()
    p=None; fitted=None;best=None;val=None
    try:
        p,parts=e6.prepare(n,y,m)
        setup=perf_counter()
        rec["setup_ms"]=1000*(setup-start)
        def objective(t):
            t=float(t)
            if t<lo-1e-12 or t>hi+1e-12:
                raise ValueError("Outside common penalty interval")
            t=min(hi,max(lo,t))
            if t not in cache:
                error=""
                try:
                    v=float(old.score(p,y,float(np.exp(t)),c,m))
                    if not np.isfinite(v):raise ArithmeticError("Nonfinite score")
                except (ArithmeticError,ValueError,RuntimeError,np.linalg.LinAlgError) as exc:
                    v=float("inf");error=str(exc)
                cache[t]=v
                records.append(dict(n=n,seed=seed,criterion=c,backend=m,optimizer=opt,
                    evaluation=len(records)+1,log_lambda=t,lambda_=float(np.exp(t)),
                    score=v if np.isfinite(v) else "",status="ok" if np.isfinite(v) else "failed",error=error))
                if len(records)==1:rec["first_ms"]=1000*(perf_counter()-start)
            return cache[t]
        def derivatives(t):
            t=float(t)
            if t not in dcache:
                rec["derivative_evaluations"]+=1
                if m!="Banded":
                    v=spectral_derivatives(p,t,c)
                else:
                    h=FD_H
                    if t-h>=lo and t+h<=hi:
                        f0,fm,fp=objective(t),objective(t-h),objective(t+h)
                        v=((fp-fm)/(2*h),(fp-2*f0+fm)/h**2)
                    else:
                        s=1. if hi-t>=t-lo else -1.
                        fs=[objective(t+s*j*h) for j in range(4)]
                        v=(s*(-3*fs[0]+4*fs[1]-fs[2])/(2*h),
                           (2*fs[0]-5*fs[1]+4*fs[2]-fs[3])/h**2)
                if not np.all(np.isfinite(v)):raise ArithmeticError("Invalid derivative")
                dcache[t]=v
            return dcache[t]
        values=np.array([objective(t) for t in grid])
        # A failed evaluation is recorded, never assigned a favorable score.
        # Only three-point finite valleys are refined; initial finite scores remain eligible.
        valleys=[i for i in range(1,len(grid)-1) if np.all(np.isfinite(values[i-1:i+2]))
            and values[i]<=values[i-1] and values[i]<=values[i+1]
            and (values[i]<values[i-1] or values[i]<values[i+1])]
        rec["basins"]=len(valleys)
        for i in valleys:
            a,b=map(float,(grid[i-1],grid[i+1]))
            if opt=="Newton":
                try:
                    if not derivatives(a)[0]<0<derivatives(b)[0]:
                        raise ValueError("No minimum derivative bracket")
                    t=_refine_root(lambda x:derivatives(x)[0],lambda x:derivatives(x)[1],
                        a,b,"newton",tol=1e-8,maxiter=100)
                    if not np.isfinite(objective(t)):raise ArithmeticError("Invalid root score")
                    continue
                except (ArithmeticError,ValueError,RuntimeError,np.linalg.LinAlgError):
                    rec["fallbacks"]+=1
            try:
                result=minimize_scalar(objective,bounds=(a,b),method="bounded",
                    options={"xatol":1e-8,"maxiter":100})
                if not result.success or not np.isfinite(objective(result.x)):
                    raise RuntimeError("Bounded refinement failed")
            except (ArithmeticError,ValueError,RuntimeError,np.linalg.LinAlgError):
                rec["refinement_failures"]+=1
        candidates=[(v,t) for t,v in cache.items() if np.isfinite(v)]
        if not candidates:raise ArithmeticError("No valid candidate")
        val,best=min(candidates)
        finish_search=perf_counter()
        rec["search_ms"]=1000*(finish_search-setup)
        lam=float(np.exp(best))
        fitted=old.fit(p,y,lam,m)
        if not np.all(np.isfinite(fitted)):raise ArithmeticError("Nonfinite fit")
        finish=perf_counter()
        rec.update(fit_ms=1000*(finish-finish_search),total_ms=1000*(finish-start),
            selected_lambda=lam,selected_score=val,selected_boundary=int(best==lo or best==hi),
            status="computed")
    except Exception as exc:
        rec["error"]=str(exc)
    rec["elapsed_ms"]=1000*(perf_counter()-start)
    rec["score_attempts"]=len(records)
    rec["score_completed"]=sum(x["status"]=="ok" for x in records)
    rec["score_failed"]=len(records)-rec["score_completed"]
    return rec,records,fitted

def validate(rec,fitted,y,ref):
    rec["reference_score"]=ref["score"]
    if rec["status"]!="computed":return
    lam=rec["selected_lambda"]
    p=old.prepare(len(y),D,y,"SVD")
    score=old.score(p,y,lam,rec["criterion"],"SVD")
    fit=old.fit(p,y,lam,"SVD")
    se=abs(rec["selected_score"]-score)/max(1.,abs(score))
    fe=np.linalg.norm(fitted-fit)/max(1.,np.linalg.norm(fit))
    rec.update(selected_score_error=float(se),fit_error=float(fe),
        gap_pct=100*(score-ref["score"])/max(abs(ref["score"]),np.finfo(float).tiny))
    if not np.isfinite(se+fe) or se>TOL or fe>TOL:
        rec["status"]="parity_failed"
    elif rec["score_failed"]:
        rec["status"]="partial_domain"
    elif rec["refinement_failures"]:
        rec["status"]="refinement_partial"
    else:
        rec["status"]="ok"

def summarize(rows):
    out=[]
    for n in NS:
        for c in ("cv","gcv"):
            for m in METHODS:
                for opt in OPTIMIZERS:
                    g=[r for r in rows if (r["n"],r["criterion"],r["backend"],r["optimizer"])==(n,c,m,opt)]
                    valid=[r for r in g if r["status"] in ("ok","partial_domain","refinement_partial")]
                    def med(k,rs):
                        v=[float(r[k]) for r in rs if r[k]!=""]
                        return float(np.median(v)) if v else ""
                    out.append(dict(n=n,criterion=c,backend=m,optimizer=opt,attempts=len(g),
                        full_valid=sum(r["status"]=="ok" for r in g),selected_fit_valid=len(valid),
                        partial_domain=sum(r["status"]=="partial_domain" for r in g),
                        median_elapsed_ms=med("elapsed_ms",g),median_valid_total_ms=med("total_ms",valid),
                        median_first_ms=med("first_ms",g),median_score_attempts=med("score_attempts",g),
                        median_derivative_calls=med("derivative_evaluations",g),
                        median_gap_pct=med("gap_pct",valid),max_abs_gap_pct=max((abs(r["gap_pct"]) for r in valid),default=""),
                        score_failures=sum(r["score_failed"] for r in g),
                        fallbacks=sum(r["fallbacks"] for r in g),refinement_failures=sum(r["refinement_failures"] for r in g)))
    write("summary.csv",out)
    old.style()
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullLocator,ScalarFormatter
    fig,axes=plt.subplots(2,2,figsize=(7.15,5.2),layout="constrained")
    for ax,(c,opt) in zip(axes.flat,[(c,opt) for c in ("cv","gcv") for opt in OPTIMIZERS]):
        for m,col in zip(METHODS,old.COLORS):
            g=[r for r in out if r["criterion"]==c and r["optimizer"]==opt and r["backend"]==m]
            ax.plot(NS,[r["median_elapsed_ms"] for r in g],marker="o",color=col,label=m)
            for r in g:
                if r["full_valid"]<r["attempts"]:
                    ax.annotate("*",(r["n"],r["median_elapsed_ms"]),xytext=(4,4),textcoords="offset points")
        ax.set(xscale="log",yscale="log",xticks=NS,xlabel="$n$",ylabel="Elapsed (ms)",title=c.upper()+" / "+opt)
        ax.xaxis.set_minor_locator(NullLocator());ax.xaxis.set_major_formatter(ScalarFormatter())
    axes[0,0].legend(frameon=False,fontsize=7)
    for ext in ("pdf","svg","png"):fig.savefig(OUT/f"adaptive_runtime.{ext}",dpi=220)
    plt.close(fig)

def main():
    OUT.mkdir(exist_ok=True)
    e8.verify_inputs();e8.verify_frozen_outputs()
    fine=e8.load_fine_reference()
    rows=[];evals=[]
    cases=[(m,opt) for m in METHODS for opt in OPTIMIZERS]
    with threadpool_limits(limits=1):
        pools=threadpool_info()
        old.exact_checks();check_derivatives()
        for n in NS:
            for seed in SEEDS:
                _,_,y=old.data(n,seed)
                for c in ("cv","gcv"):
                    shift=(seed+(c=="gcv"))%len(cases)
                    results=[]
                    for m,opt in cases[shift:]+cases[:shift]:
                        results.append(run_case(n,seed,c,m,opt,y))
                    for rec,records,fit in results:
                        validate(rec,fit,y,fine[(n,seed,c)])
                        rows.append(rec);evals.extend(records)
            write("raw.csv",rows);write("evaluations.csv",evals)
            print(f"Completed n={n}: {len(rows)} searches",flush=True)
        summarize(rows)
    assert len(rows)==len(NS)*len(SEEDS)*2*len(cases)==192
    assert len(evals)==sum(r["score_attempts"] for r in rows)
    failures=[r for r in evals if r["status"]=="failed"]
    if failures:write("failed_evaluations.csv",failures)
    manifest=dict(experiment="Experiment009",source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        runner=os.environ.get("RUNNER_NAME",platform.node()),numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,
        n=NS,d=D,seeds=SEEDS,scan=SCAN,fd_step=FD_H,searches=len(rows),
        score_attempts=len(evals),score_failures=len(failures),kkt_threshold=1e-7,parity_threshold=TOL,
        exp008_manifest_sha256=e8.sha256(e8.OUT/"manifest.json"),
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name!="manifest.json"})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print("Experiment009 complete",json.dumps({k:manifest[k] for k in ("searches","score_attempts","score_failures")}),flush=True)

if __name__=="__main__":main()
