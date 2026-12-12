"""Experiment009: matched adaptive finite-interval CV/GCV searches."""
from __future__ import annotations
import csv, hashlib, importlib.util, json, os, platform, re, subprocess, sys
from pathlib import Path
from time import perf_counter
import numpy as np
import scipy
from scipy.optimize import minimize_scalar, minimize, brentq
from scipy.special import expit
from threadpoolctl import threadpool_limits, threadpool_info

HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
ROOT=HERE.parents[3]
REF=Path(os.environ["EXP010_REFERENCE"]).resolve()
REF_SHA="faf955051fa7377e07aebd3f7c4e51e1e1ecb923"
assert subprocess.check_output(["git","rev-parse","HEAD"],cwd=REF,text=True).strip()==REF_SHA
sys.path.insert(0,str(REF/"src"))
spec=importlib.util.spec_from_file_location("csda_exp008",REF/"paper/csda-numerical-methods-for-cv-I/experiments/experiment008/run.py")
e8=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=e8
spec.loader.exec_module(e8)
e6,old,D=e8.exp6,e8.old,e8.D
from trendestimation.criteria import _refine_root
NS=(64,128,256,512)
SEEDS=old.SEEDS
METHODS=old.METHODS
OPTIMIZERS=("Grid-100","Brent-bounded","Brent-root","Newton","Secant","Bisection","L-BFGS-B")
SPACES=("log-lambda","smoothness")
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


def run_case(n,seed,c,m,opt,space,y,ref_p,ref_score):
    tl,th=map(float,np.log(old.grid(n,D,2)))
    def ss(rho,t):return float(expit(np.log(rho)+t).mean())
    lo,hi=(tl,th) if space=="log-lambda" else (ss(ref_p[0],tl),ss(ref_p[0],th))
    width=hi-lo
    rec=dict(n=n,d=D,seed=seed,criterion=c,backend=m,optimizer=opt,coordinate=space,
        derivative="none" if opt in ("Grid-100","Brent-bounded") else "finite-difference" if m=="Banded" else "analytic",
        status="failed",setup_ms="",first_ms="",selection_ms="",fit_ms="",total_ms="",elapsed_ms="",
        score_attempts=0,score_completed=0,score_failed=0,derivative_calls=0,inverse_calls=0,
        smoothness_evaluations=0,inverse_ms=0.,factor_calls="",trace_calls="",basins=0,
        fallbacks=0,refinement_failures=0,selected_lambda="",selected_smoothness="",selected_score="",
        reference_score=ref_score,gap_pct="",score_error="",fit_error="",max_candidate_error="",error="")
    cache={};mapping={};dcache={};records=[];start=perf_counter();p=None;fitted=None
    try:
        p,_=e6.prepare(n,y,m);setup=perf_counter();rec["setup_ms"]=1000*(setup-start)
        def local_s(t):
            rec["smoothness_evaluations"]+=1
            return p.smoothness(float(np.exp(t))) if m=="Banded" else ss(p[0],t)
        def to_t(x):
            if space=="log-lambda":return x
            if x in mapping:return mapping[x]
            begin=perf_counter();rec["inverse_calls"]+=1
            try:
                t=tl if x==lo else th if x==hi else brentq(lambda t:local_s(t)-x,tl,th,xtol=1e-8,maxiter=100)
                recovered=local_s(t)
                if not np.isfinite(recovered) or abs(recovered-x)>5e-7:raise ArithmeticError("Smoothness inversion mismatch")
                mapping[x]=t;return t
            finally:rec["inverse_ms"]+=1000*(perf_counter()-begin)
        def objective(x):
            x=float(x)
            if not lo-1e-12<=x<=hi+1e-12:raise ValueError("Outside common interval")
            x=min(hi,max(lo,x))
            if x not in cache:
                t=None;err=""
                try:
                    t=to_t(x);v=float(old.score(p,y,float(np.exp(t)),c,m))
                    if not np.isfinite(v):raise ArithmeticError("Nonfinite score")
                except (ArithmeticError,ValueError,RuntimeError,np.linalg.LinAlgError) as exc:
                    v=float("inf");err=str(exc)
                cache[x]=(v,t)
                records.append(dict(n=n,seed=seed,criterion=c,backend=m,optimizer=opt,coordinate=space,
                    evaluation=len(records)+1,x=x,log_lambda=t if t is not None else "",
                    score=v if np.isfinite(v) else "",status="ok" if np.isfinite(v) else "failed",error=err))
                if len(records)==1:rec["first_ms"]=1000*(perf_counter()-start)
            return cache[x][0]
        def derivatives(x):
            x=float(x)
            if x not in dcache:
                rec["derivative_calls"]+=1
                if m!="Banded":
                    t=to_t(x);g,H=spectral_derivatives(p,t,c)
                    if space=="smoothness":
                        w=expit(np.log(p[0])+t);a=expit(-np.log(p[0])-t)
                        sp=float(np.mean(w*a));spp=float(np.mean(w*a*(a-w)))
                        g,H=g/sp,H/sp**2-g*spp/sp**3
                else:
                    h=FD_H if space=="log-lambda" else FD_H*width
                    if x-h>=lo and x+h<=hi:
                        fm,fp=objective(x-h),objective(x+h)
                        g=(fp-fm)/(2*h)
                        H=(fp-2*objective(x)+fm)/h**2 if opt=="Newton" else 0.
                    else:
                        d=1. if hi-x>=x-lo else -1.
                        f0,f1,f2=[objective(x+d*j*h) for j in range(3)]
                        g=d*(-3*f0+4*f1-f2)/(2*h)
                        H=(2*f0-5*f1+4*f2-objective(x+d*3*h))/h**2 if opt=="Newton" else 0.
                if not np.isfinite(g+H):raise ArithmeticError("Invalid derivative")
                dcache[x]=(g,H)
            return dcache[x]
        grid=np.linspace(lo,hi,100 if opt=="Grid-100" else SCAN)
        vals=np.array([objective(x) for x in grid])
        valleys=[i for i in range(1,len(grid)-1) if np.all(np.isfinite(vals[i-1:i+2]))
                 and vals[i]<=vals[i-1] and vals[i]<=vals[i+1]
                 and (vals[i]<vals[i-1] or vals[i]<vals[i+1])]
        rec["basins"]=len(valleys)
        def bounded(a,b):
            z=minimize_scalar(objective,bounds=(a,b),method="bounded",options={"xatol":1e-8,"maxiter":100})
            if not z.success or not np.isfinite(objective(z.x)):raise RuntimeError("Bounded refinement failed")
            return z.x
        if opt!="Grid-100":
            for i in valleys:
                a,b=map(float,(grid[i-1],grid[i+1]))
                try:
                    if opt=="Brent-bounded":x=bounded(a,b)
                    elif opt=="L-BFGS-B":
                        scale=max(abs(objective(a)),abs(objective(b)),np.finfo(float).tiny);span=b-a
                        def fun(u):
                            x=a+span*float(u[0])
                            return objective(x)/scale,np.array([derivatives(x)[0]*span/scale])
                        z=minimize(fun,np.array([0.5]),jac=True,method="L-BFGS-B",bounds=[(0.,1.)],
                                   options={"ftol":np.finfo(float).eps,"gtol":1e-8,"maxiter":100})
                        if not z.success:raise RuntimeError(str(z.message))
                        x=a+span*float(z.x[0])
                    else:
                        code={"Brent-root":"brentq","Newton":"newton","Secant":"secant","Bisection":"bisect"}[opt]
                        if not derivatives(a)[0]<0<derivatives(b)[0]:raise ValueError("No minimum derivative bracket")
                        x=_refine_root(lambda x:derivatives(x)[0],lambda x:derivatives(x)[1],a,b,code,tol=1e-8,maxiter=100)
                    if not np.isfinite(objective(x)):raise ArithmeticError("Invalid refined score")
                except (ArithmeticError,ValueError,RuntimeError,np.linalg.LinAlgError):
                    if opt=="Brent-bounded":rec["refinement_failures"]+=1;continue
                    rec["fallbacks"]+=1
                    try:bounded(a,b)
                    except (ArithmeticError,ValueError,RuntimeError,np.linalg.LinAlgError):rec["refinement_failures"]+=1
        candidates=[(v,x,t) for x,(v,t) in cache.items() if np.isfinite(v)]
        if not candidates:raise ArithmeticError("No valid candidates")
        v,x,t=min(candidates);stop=perf_counter();lam=float(np.exp(t))
        rec["selection_ms"]=1000*(stop-setup);fitted=old.fit(p,y,lam,m)
        if not np.all(np.isfinite(fitted)):raise ArithmeticError("Invalid selected fit")
        end=perf_counter();rec.update(fit_ms=1000*(end-stop),total_ms=1000*(end-start),
                     selected_lambda=lam,selected_score=v,status="computed")
    except Exception as exc:rec["error"]=str(exc)
    rec["elapsed_ms"]=1000*(perf_counter()-start)
    rec["score_attempts"]=len(records);rec["score_completed"]=sum(z["status"]=="ok" for z in records)
    rec["score_failed"]=len(records)-rec["score_completed"]
    if m=="Banded" and p is not None:rec["factor_calls"]=p.factor_calls;rec["trace_calls"]=p.trace_calls
    if rec["status"]=="computed":
        lam=rec["selected_lambda"];v=old.score(ref_p,y,lam,c,"SVD");h=old.fit(ref_p,y,lam,"SVD")
        se=abs(v-rec["selected_score"])/max(1.,abs(v));fe=float(np.linalg.norm(fitted-h)/max(1.,np.linalg.norm(h)))
        maxerr=0.
        for z in records:
            if z["status"]=="ok":
                truth=old.score(ref_p,y,float(np.exp(z["log_lambda"])),c,"SVD")
                maxerr=max(maxerr,abs(z["score"]-truth)/max(1.,abs(truth)))
        rec.update(score_error=se,fit_error=fe,max_candidate_error=maxerr,selected_smoothness=ss(ref_p[0],np.log(lam)),
                   gap_pct=100*(v-ref_score)/max(abs(ref_score),np.finfo(float).tiny))
        rec["status"]=("parity_failed" if max(se,fe,maxerr)>TOL else "partial_domain" if rec["score_failed"]
                       else "refinement_partial" if rec["refinement_failures"] else "ok")
    return rec,records

def main():
    OUT.mkdir(exist_ok=False)
    fine={(int(z["n"]),int(z["seed"]),z["criterion"]):float(z["score1000_reference"])
          for z in e8.read_csv(HERE.parent/"experiment008/outputs/grid_resolution.csv")}
    assert len(fine)==36
    rows=[];evals=[];cases=[(m,o,s) for m in METHODS for o in OPTIMIZERS for s in SPACES]
    with threadpool_limits(limits=1):
        pools=threadpool_info();old.exact_checks();check_derivatives()
        _,_,yy=old.data(16,99)
        p=old.prepare(16,D,yy,"Right");b=old.prepare(16,D,yy,"Banded")
        for t in (-4.,0.,3.):
            np.testing.assert_allclose(b.smoothness(np.exp(t)),expit(np.log(p[0])+t).mean(),atol=1e-9)
        for n in NS:
            for seed in SEEDS:
                _,_,y=old.data(n,seed);ref=old.prepare(n,D,y,"SVD")
                for c in ("cv","gcv"):
                    shift=(n+seed+(c=="gcv"))%len(cases)
                    for m,opt,s in cases[shift:]+cases[:shift]:
                        rec,ev=run_case(n,seed,c,m,opt,s,y,ref,fine[(n,seed,c)])
                        rows.append(rec);evals.extend(ev)
                    write("raw.csv",rows);write("evaluations.csv",evals)
                    print(f"n={n} seed={seed} {c}: {len(rows)} searches",flush=True)
    assert len(rows)==1344 and len(evals)==sum(x["score_attempts"] for x in rows)
    failures=[x for x in evals if x["status"]=="failed"]
    if failures:write("failed_evaluations.csv",failures)
    from collections import Counter
    manifest=dict(experiment="Experiment010",source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        reference_source=REF_SHA,runner=os.environ.get("RUNNER_NAME",platform.node()),numpy=np.__version__,scipy=scipy.__version__,
        threadpools=pools,n=NS,d=D,seeds=SEEDS,criteria=["cv","gcv"],backends=METHODS,optimizers=OPTIMIZERS,coordinates=SPACES,
        scan=SCAN,grid=100,parity_tolerance=TOL,kkt_threshold=1e-7,searches=len(rows),score_attempts=len(evals),
        status_counts=dict(Counter(x["status"] for x in rows)),
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob("*.csv")})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(manifest["status_counts"],flush=True)
if __name__=="__main__":main()
