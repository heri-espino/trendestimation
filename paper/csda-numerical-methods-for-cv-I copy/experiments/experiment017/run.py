"""Matched empirical-reference timing, separate criterion searches; frozen grids."""
from pathlib import Path
import csv, hashlib, json, os, platform, subprocess, sys
from time import perf_counter
import numpy as np
import scipy
from scipy.linalg import svd,eigh,inv,cho_solve_banded
from scipy.special import expit
from scipy.stats import beta
from threadpoolctl import threadpool_limits,threadpool_info
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"outputs"
sys.path.insert(0,str(HERE.parent/"experiment016"))
from benchmark import right_svd
sys.path.insert(0,str(ROOT/"paper/benchmarks/experiment006"))
from selected_inverse import BandedTrace,selected_inverse
NS=(32,64,128,256,512); MS=(100,400); SEEDS=(101,102,103)
METHODS=("SVD","Right","Gram","Banded","Naive")
CRITERIA=("cv","gcv","sure"); D=3; SIGMA2=.25; TOL=2e-6
def write(name,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def prepare(y,d,m,c,tol):
    n=len(y);r=n-d;diff=np.diff(y,n=d);mu=float(diff.mean())
    # Only contiguous stencils touching i are excluded; O(n) prefix sums.
    delta=None
    if c=="cv":
        i=np.arange(n);lo=np.maximum(0,i-d);hi=np.minimum(r,i+1)
        prefix=np.r_[0.,np.cumsum(diff)]
        delta=mu-(prefix[-1]-(prefix[hi]-prefix[lo]))/(r-(hi-lo))
    if m=="Banded":
        b=BandedTrace(n,d);a=b.shift/r
        def solve(lam):
            L=b.factor(lam)
            # Stable RHS for correction, avoiding large polynomial shift.
            rhs=np.column_stack((lam*np.asarray(b.D.T@(diff-mu)).ravel(),lam*b.shift))
            e,k=cho_solve_banded((L,True),rhs,check_finite=False).T
            tau=y-e
            eq=lam*np.asarray(b.D.T@(b.D@tau-mu)).ravel()
            err=float(np.linalg.norm(e-eq)/max(1.,np.linalg.norm(y),np.linalg.norm(y+lam*mu*b.shift)))
            kerr=float(np.linalg.norm(k+lam*np.asarray(b.D.T@(b.D@k)).ravel()-lam*b.shift)/max(1.,np.linalg.norm(lam*b.shift)))
            if not np.isfinite(err+kerr) or max(err,kerr)>tol:raise ArithmeticError(f"KKT residuals: fit={err}, response={kerr}")
            return L,e,k,max(err,kerr)
        def score(lam):
            L,e,k,err=solve(lam);Z=selected_inverse(L)
            den=b.inverse_deficit_diagonal(lam,Z)
            if np.any(den<=0):raise ArithmeticError("invalid leverage deficit")
            removed=den.sum()-a@k
            if removed<=0:raise ArithmeticError("invalid trace deficit")
            val=np.mean(((e+delta*k)/den)**2) if c=="cv" else n*(e@e)/removed**2 if c=="gcv" else (e@e)/n+SIGMA2*(1-2*removed/n)
            return float(val),err
        return mu,score,lambda lam:y-solve(lam)[1]
    mat=np.diff(np.eye(n),n=d,axis=0);h=mat.sum(axis=0);a=h/r
    if m=="Naive":
        Q=mat.T@mat;eye=np.eye(n)
        def calc(lam):
            H=inv(eye+lam*Q,check_finite=False)
            k=lam*(H@h);e=y-H@y-mu*k
            return H,e,k
        def score(lam):
            H,e,k=calc(lam);den=1-H.diagonal();removed=den.sum()-a@k
            if np.any(den<=0) or removed<=0:raise ArithmeticError("invalid deficit")
            return float(np.mean(((e+delta*k)/den)**2) if c=="cv" else n*(e@e)/removed**2 if c=="gcv" else (e@e)/n+SIGMA2*(1-2*removed/n)),""
        return mu,score,lambda lam:y-calc(lam)[1]
    if m=="SVD":
        U,s,vt=svd(mat,full_matrices=False,lapack_driver="gesvd");rho=s*s;V=vt.T;g=U.sum(axis=0)/s
    elif m=="Right":
        s,vt=right_svd(mat);rho=s*s;V=vt.T;g=(V.T@h)/rho
    else:
        rho,V=eigh(mat.T@mat,subset_by_index=(d,n-1));g=(V.T@h)/rho
    if np.any(rho<=0):raise ArithmeticError("invalid spectrum")
    V=np.ascontiguousarray(V);z=V.T@y-mu*g;gamma=(a@V)*g;lr=np.log(rho)
    B=V**2 if c=="cv" else None
    def weights(lam):return expit(np.log(lam)+lr)
    def score(lam):
        w=weights(lam);wz=w*z
        if c=="cv":
            value=np.mean(((V@wz+delta*(V@(w*g)))/(B@w))**2)
        else:
            removed=(1-gamma)@w
            if removed<=0:raise ArithmeticError("invalid trace deficit")
            rss=wz@wz
            value=n*rss/removed**2 if c=="gcv" else rss/n+SIGMA2*(1-2*removed/n)
        return float(value),""
    return mu,score,lambda lam:y-V@(weights(lam)*z)
def search(n,M,seed,c,m,protocol,lams,y):
    row=dict(n=n,M=M,d=D,seed=seed,criterion=c,method=m,protocol=protocol,mu="",status="failed",planned=M,attempted=0,completed=0,setup_ms="",first_ms="",scoring_ms="",fit_ms="",total_ms="",elapsed_until_failure_ms="",best_index="",best_score="",best_lambda="",prefix_score_error="",fit_error="",same_minimum="",max_kkt="",error="")
    tol=1e-7 if protocol=="strict" else 1e-6;values=[];trace=[];fit=None;kkt=[];t=perf_counter()
    try:
        mu,score,reconstruct=prepare(y,D,m,c,tol);t1=perf_counter();row.update(mu=mu,setup_ms=1000*(t1-t))
        for j,lam in enumerate(lams,1):
            row["attempted"]=j
            try:
                v,k=score(lam)
                if not np.isfinite(v):raise ArithmeticError("nonfinite score")
            except Exception as exc:
                trace.append(dict(index=j,lambda_=lam,score="",kkt="",status="failed",error=str(exc)))
                raise
            values.append(v);row["completed"]=j
            if k!="":kkt.append(k)
            trace.append(dict(index=j,lambda_=lam,score=v,kkt=k,status="ok",error=""))
            if j==1:row["first_ms"]=1000*(perf_counter()-t)
        t2=perf_counter();i=int(np.argmin(values));fit=reconstruct(lams[i])
        if not np.all(np.isfinite(fit)):raise ArithmeticError("nonfinite fit")
        t3=perf_counter();row.update(status="computed",scoring_ms=1000*(t2-t1),fit_ms=1000*(t3-t2),total_ms=1000*(t3-t),best_index=i+1,best_score=values[i],best_lambda=lams[i])
    except Exception as exc:row.update(error=str(exc),elapsed_until_failure_ms=1000*(perf_counter()-t))
    if kkt:row["max_kkt"]=max(kkt)
    return row,np.array(values),fit,trace
def compare(result,reference):
    row,v,f,_=result;rr,rv,rf,_=reference
    if rr["status"] not in ("computed","ok") or len(rv)!=row["M"]:raise RuntimeError("incomplete SVD")
    if len(v):row["prefix_score_error"]=float(np.max(np.abs(v-rv[:len(v)])/np.maximum(1,np.abs(rv[:len(v)]))))
    if row["status"]=="computed":
        same=row["best_index"]==rr["best_index"];err=float(np.linalg.norm(f-rf)/max(1,np.linalg.norm(rf)))
        row.update(same_minimum=int(same),fit_error=err,status="ok" if same and err<=TOL and row["prefix_score_error"]<=TOL else "parity_failed")
def main():
    OUT.mkdir(exist_ok=False)
    source=HERE.parent/"experiment014"/"outputs"/"inverse_points.csv"
    with source.open(newline="") as f:points=[r for r in csv.DictReader(f) if r["repeat"]=="1"]
    rows=[];traces=[];selected=[]
    with threadpool_limits(limits=1):
        # Validate every backend against independently implemented Experiment016.
        from run import Prepared
        for c in CRITERIA:
            y=np.random.default_rng(17).normal(size=18);ref=Prepared(y,D)
            for m in METHODS:
                mu,score,fit=prepare(y,D,m,c,1e-7)
                for lam in (.02,1.,100.):
                    w=lam*ref.rho/(1+lam*ref.rho)
                    np.testing.assert_allclose(score(lam)[0],ref.evaluate(w,c)[0],rtol=1e-6,atol=1e-7)
                    np.testing.assert_allclose(fit(lam),y-ref.V@(w*ref.z),rtol=1e-6,atol=1e-7)
        for c in CRITERIA:
            for n in NS:
                x=np.linspace(0,1,n);f=.6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)
                for M in MS:
                    pp=sorted([r for r in points if int(r["n"])==n and int(r["M"])==M],key=lambda r:int(r["index"]))
                    lams=np.array([float(r["lambda_"]) for r in pp]);assert len(lams)==M and np.all(np.diff(lams)>0)
                    np.testing.assert_allclose([float(r["s_target"]) for r in pp],np.arange(1,M+1)/(M+1),rtol=0,atol=1e-15)
                    for seed in SEEDS:
                        y=f+.5*np.random.default_rng(seed).normal(size=n)
                        shift=(seed+CRITERIA.index(c)+(M==400))%5;order=METHODS[shift:]+METHODS[:shift]
                        results={m:search(n,M,seed,c,m,"strict",lams,y) for m in order}
                        extra=search(n,M,seed,c,"Banded","relaxed",lams,y)
                        for result in [results[m] for m in METHODS]+[extra]:
                            compare(result,results["SVD"]);row,v,fit,trace=result
                            rows.append(row);traces.extend(dict(n=n,M=M,seed=seed,criterion=c,method=row["method"],protocol=row["protocol"],**t) for t in trace)
                            if row["method"]=="SVD":
                                selected.append(dict(n=n,M=M,seed=seed,criterion=c,mu=row["mu"],s=row["best_index"]/(M+1),score=row["best_score"],signal_rmse=float(np.sqrt(np.mean((fit-f)**2)))))
                    write("raw_timings.csv",rows);write("candidate_scores.csv",traces);write("selected.csv",selected)
                    print(f"{c} n={n} M={M}: {len(rows)} searches",flush=True)
        pools=threadpool_info()
    assert len(rows)==540 and len(selected)==90 and sum(r["planned"] for r in rows)==135000
    assert all(r["status"]=="ok" for r in rows if r["method"]=="SVD")
    manifest=dict(experiment="Experiment017",source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE,text=True).strip(),runner=os.getenv("RUNNER_NAME",platform.node()),platform=platform.platform(),python=sys.version,numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,grid_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
if __name__=="__main__":main()
