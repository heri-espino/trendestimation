"""Development pilot for prospective Experiment011; historical data untouched."""
from pathlib import Path
import csv,gzip,hashlib,json,os,platform,subprocess
from collections import Counter
from itertools import product
from time import perf_counter
import numpy as np
import scipy
from scipy.stats import beta
from scipy.optimize import minimize_scalar
from threadpoolctl import threadpool_limits,threadpool_info
import engine as e
HERE=Path(__file__).resolve().parent;OUT=HERE/"outputs"
N=(64,128,256,512);SIGMAS=(.125,.25,.5,1.,2.);TRENDS=("linear","beta")
REPS=(1,2);CRITS=("cv","gcv");BACKENDS=("Right","Gram","Banded","SVD")
COORDS=("log-lambda","smoothness");METHODS=("Grid-10","Grid-50","Grid-100","Brent-bounded","Brent-root","Newton")
def write(path,rows):
    op=gzip.open if path.suffix==".gz" else open
    with op(path,"wt",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def dataset(n,rep,trend,sigma):
    x=np.linspace(0,1,n);f=4*np.arange(1,n+1)/n if trend=="linear" else .6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)
    eps=np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261211,n,rep]))).normal(size=n)
    return x,f,eps,f+sigma*eps
def reference(p,y,c,n):
    ts=np.log(e.old.grid(n,3,4097))
    # Use frozen scalar score rather than assume a private batch API.
    v=np.array([e.old.score(p,y,np.exp(t),c,"SVD") for t in ts])
    if not np.all(np.isfinite(v)):raise ArithmeticError("Nonfinite reference")
    i=int(np.argmin(v));cand=[(float(v[0]),float(ts[0])),(float(v[-1]),float(ts[-1])),(float(v[i]),float(ts[i]))]
    valleys=np.flatnonzero((v[1:-1]<=v[:-2])&(v[1:-1]<=v[2:])&((v[1:-1]<v[:-2])|(v[1:-1]<v[2:])))+1
    for i in valleys:
        z=minimize_scalar(lambda t:e.old.score(p,y,np.exp(t),c,"SVD"),bounds=(ts[i-1],ts[i+1]),method="bounded",options={"xatol":1e-10})
        if z.success and np.isfinite(z.fun):cand.append((float(z.fun),float(z.x)))
    score,t=min(cand);rho,V,B,z=p;w=rho/rho.max();wz=w*z
    low=float(np.mean(((V@wz)/(B@w))**2)) if c=="cv" else float(n*(wz@wz)/w.sum()**2)
    high=float(np.mean(((V@z)/B.sum(axis=1))**2)) if c=="cv" else float(n*(z@z)/(n-3)**2)
    return score,t,ts,v,len(valleys),low,high
def main():
    OUT.mkdir(exist_ok=False);registry=[];allseries=[]
    for n,rep,trend,sigma in product(N,range(1,21),TRENDS,SIGMAS):
        x,f,eps,y=dataset(n,rep,trend,sigma);sid=f"n{n}-r{rep:02d}-{trend}-sd{sigma:g}"
        registry.append(dict(series_id=sid,n=n,replicate=rep,trend=trend,sigma=sigma,split="development" if rep<=5 else "confirmation",
            snr_db=10*np.log10(np.var(f)/sigma**2),noise_rms=float(np.sqrt(np.mean((sigma*eps)**2))),sha256_y=hashlib.sha256(y.astype("<f8").tobytes()).hexdigest()))
        allseries.extend(dict(series_id=sid,i=i+1,x=a,signal=b,epsilon=c,observation=d) for i,(a,b,c,d) in enumerate(zip(x,f,eps,y)))
    assert len(registry)==800
    write(OUT/"series_registry.csv",registry);write(OUT/"series.csv.gz",allseries);del allseries
    cases=list(product(BACKENDS,METHODS,COORDS));rows=[];refs=[];profiles=[];start=perf_counter()
    with threadpool_limits(limits=1):
        pools=threadpool_info();e.old.exact_checks();e.check_derivatives()
        for n in N:
            with gzip.open(OUT/f"evaluations_n{n}.csv.gz","wt",encoding="utf-8",newline="") as tf:
                writer=None
                for rep,trend,sigma in product(REPS,TRENDS,SIGMAS):
                    x,f,eps,y=dataset(n,rep,trend,sigma);sid=f"n{n}-r{rep:02d}-{trend}-sd{sigma:g}"
                    ref=e.old.prepare(n,3,y,"SVD")
                    for c in CRITS:
                        v,t,ts,vs,basins,low,high=reference(ref,y,c,n)
                        refs.append(dict(series_id=sid,n=n,replicate=rep,trend=trend,sigma=sigma,d=3,criterion=c,
                             reference_score=v,reference_log_lambda=t,reference_basins=basins,limit_zero=low,limit_infinity=high))
                        if rep==1:
                            profiles.extend(dict(series_id=sid,n=n,trend=trend,sigma=sigma,criterion=c,log_lambda=float(a),
                                score=float(b),relative_gap=float((b-v)/max(abs(v),np.finfo(float).eps))) for a,b in zip(ts,vs))
                        rng=np.random.default_rng(np.random.SeedSequence([20261212,n,rep,int(1000*sigma),TRENDS.index(trend),CRITS.index(c)]))
                        for order,idx in enumerate(rng.permutation(len(cases))):
                            m,opt,s=cases[idx];row,ev=e.run_case(n,rep,c,m,opt,s,y,ref,v)
                            row=dict(series_id=sid,trend=trend,sigma=sigma,replicate=rep,order=order,**row)
                            row["quality_pass"]=int(row["status"]=="ok" and row["gap_pct"]!="" and float(row["gap_pct"])<=.01)
                            if row["selected_lambda"]!="":
                                h=e.old.fit(ref,y,float(row["selected_lambda"]),"SVD")
                                row["latent_rmse"]=float(np.sqrt(np.mean((h-f)**2)))
                                row["boundary"]=int(np.isclose(np.log(row["selected_lambda"]),ts[0],rtol=0,atol=1e-8) or np.isclose(np.log(row["selected_lambda"]),ts[-1],rtol=0,atol=1e-8))
                            else:row["latent_rmse"]=row["boundary"]=""
                            rows.append(row)
                            for z in ev:
                                z=dict(series_id=sid,trend=trend,sigma=sigma,replicate=rep,**z)
                                if writer is None:writer=csv.DictWriter(tf,fieldnames=list(z));writer.writeheader()
                                writer.writerow(z)
                    print(f"{sid}: {len(rows)} pilot searches",flush=True)
                    write(OUT/"raw.csv",rows);write(OUT/"reference.csv",refs)
    assert len(rows)==7680 and len(refs)==160
    write(OUT/"profiles.csv.gz",profiles)
    manifest=dict(experiment="Experiment011 visualization development pilot",source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=e.ROOT,text=True).strip(),
        historical_reference=e.REF_SHA,runner=os.environ.get("RUNNER_NAME",platform.node()),numpy=np.__version__,scipy=scipy.__version__,
        platform=platform.platform(),threadpools=pools,registry_series=len(registry),timed_series=80,reference_profiles=len(refs),
        n=N,d=3,sigma=SIGMAS,trends=TRENDS,replicates=REPS,criteria=CRITS,backends=BACKENDS,coordinates=COORDS,methods=METHODS,
        searches=len(rows),score_attempts=sum(z["score_attempts"] for z in rows),status_counts=dict(Counter(z["status"] for z in rows)),
        quality_pass=sum(z["quality_pass"] for z in rows),reference_grid=4097,quality_gap_pct=.01,wall_s=perf_counter()-start,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8");print(manifest["status_counts"],flush=True)
if __name__=="__main__":main()
