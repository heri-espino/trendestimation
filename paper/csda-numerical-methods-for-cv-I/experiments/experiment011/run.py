"""Prefix-only beta-mixture illustration; do not rerun computational benchmarks."""
from __future__ import annotations
import argparse,csv,hashlib,json,subprocess,sys,os
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import expit
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/"experiment005"))
import run as old
import matplotlib.pyplot as plt
N=128
CUTOFF=.7
SEED=32
WINDOW=8
CRITERIA=("cv","gcv")
ORDERS=range(1,7)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def put(name,s):(OUT/name).write_bytes((s.rstrip()+"\n").encode("utf-8"))
def select(train,d,c):
    n=len(train);p=old.prepare(n,d,train,"SVD");rho,V,B,z=p
    ts=np.linspace(-25,35,6001)
    scores,e,w=old.batch(p,train,ts,c)
    candidates=[(float(scores[0]),train-e[:,0],float(w[:,0].mean()),float(np.exp(ts[0])),"grid"),
                (float(scores[-1]),train-e[:,-1],float(w[:,-1].mean()),float(np.exp(ts[-1])),"grid")]
    for i in np.where((scores[1:-1]<scores[:-2])&(scores[1:-1]<scores[2:]))[0]+1:
        r=minimize_scalar(lambda t:old.score(p,train,np.exp(t),c,"SVD"),bounds=(ts[i-1],ts[i+1]),method="bounded")
        lam=float(np.exp(r.x))
        candidates.append((float(r.fun),old.fit(p,train,lam,"SVD"),float(expit(np.log(rho)+r.x).mean()),lam,"refined"))
    for weights,s,lam in [(rho/rho.max(),0.,0.),(np.ones_like(rho),1.,float("inf"))]:
        wz=weights*z;resid=V@wz
        v=np.mean((resid/(B@weights))**2) if c=="cv" else n*(wz@wz)/weights.sum()**2
        candidates.append((float(v),train.copy() if s==0 else train-resid,s,lam,"endpoint"))
    return min(candidates,key=lambda t:t[0])
def continue_fit(h,d,k):
    degree=d-1;u=np.arange(-(WINDOW-1),1)/(WINDOW-1);up=np.arange(1,k+1)/(WINDOW-1)
    if not degree:return np.repeat(h[-1],k)
    co=np.linalg.lstsq(np.column_stack([u**j for j in range(1,degree+1)]),h[-WINDOW:]-h[-1],rcond=None)[0]
    return h[-1]+np.column_stack([up**j for j in range(1,degree+1)])@co
def main():
    OUT.mkdir(exist_ok=True)
    x,f,y=old.data(N,SEED);n=int(np.sum(x<=CUTOFF));k=N-n
    assert (n,k)==(89,39) and x[n-1]<=CUTOFF<x[n]
    train=y[:n].copy()
    rows=[];paths={}
    for d in ORDERS:
        for c in CRITERIA:
            obj,h,s,lam,kind=select(train,d,c)
            pred=continue_fit(h,d,k)
            assert len(h)==n and len(pred)==k and np.all(np.isfinite(np.r_[h,pred]))
            # All evaluation involving the latent/future series happens after selection.
            rows.append(dict(d=d,criterion=c,score=obj,smoothness=s,lambda_=lam,selection=kind,
                        trend_rmse=float(np.sqrt(np.mean((h-f[:n])**2))),
                        future_rmse=float(np.sqrt(np.mean((pred-f[n:])**2)))))
            paths[d,c]=np.r_[h,pred]
    # Verify the fitted trends and predictions do not depend on any held-out values.
    y_alt=y.copy();y_alt[n:]+=12345
    for d in ORDERS:
        for c in CRITERIA:
            obj,h,s,lam,kind=select(y_alt[:n],d,c)
            np.testing.assert_allclose(np.r_[h,continue_fit(h,d,k)],paths[d,c],rtol=0,atol=1e-11)
    write("forecast.csv",rows)
    write("forecast_series.csv",[dict(x=x[i],signal=f[i],observation=y[i],region="historical" if i<n else "future",
          **{f"d{d}_{c}":paths[d,c][i] for d in ORDERS for c in CRITERIA}) for i in range(N)])
    findings=[]
    for c in CRITERIA:
        r=[z for z in rows if z["criterion"]==c]
        best=min(r,key=lambda z:z["score"]);future=min(r,key=lambda z:z["future_rmse"])
        findings.append(f"{c.upper()} selects $d={best['d']}$ (future signal RMSE {best['future_rmse']:.4g}); "
                        f"the smallest observed future RMSE is {future['future_rmse']:.4g} at $d={future['d']}$." )
    put("forecast_findings.tex"," ".join(findings)+" These are single-realization diagnostics, not a general forecast-risk ranking.")
    log_future=render(x,f,y,n,rows,paths)
    put("manifest.json",json.dumps(dict(experiment="Experiment011",source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
        runner=os.getenv("RUNNER_NAME","local"),total_points=N,training_points=n,future_points=k,cutoff=CUTOFF,
        last_training_x=float(x[n-1]),first_future_x=float(x[n]),seed=SEED,window=WINDOW,
        orders=list(ORDERS),criteria=CRITERIA,log_future_axis=log_future,figure_revision=2,holdout_invariance_verified=True,
        hashes={p.name:digest(p) for p in OUT.iterdir() if p.is_file() and p.name!="manifest.json"}),indent=2))
def render(x,f,y,n,rows,paths):
    train=y[:n]
    old.style()
    fig=plt.figure(figsize=(7.15,3.6),layout="constrained")
    gs=fig.add_gridspec(2,2,width_ratios=[1.42,1])
    a=fig.add_subplot(gs[:,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,1])
    a.axvspan(CUTOFF,1,color="#dddddd",alpha=.5)
    a.scatter(x[:n],train,s=8,color="#999999",alpha=.8)
    a.scatter(x[n:],y[n:],s=9,facecolors="none",edgecolors="#777777",linewidths=.6)
    a.plot(x,f,"k--",label="Signal",lw=1.4,zorder=4)
    for d in ORDERS:a.plot(x,paths[d,"cv"],label=f"$d={d}$",lw=1)
    a.set(xlabel="$x$",ylabel="Value",title="(a) CV-selected fits",ylim=(-1,6),xlim=(0,1))
    a.legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    dvals=np.arange(1,7);width=.36
    for ax,key,title in [(b,"trend_rmse","(b) Historical RMSE"),(cax,"future_rmse","(c) Future RMSE")]:
        for i,(criterion,col) in enumerate(zip(CRITERIA,old.COLORS)):
            v=[r[key] for r in rows if r["criterion"]==criterion]
            ax.bar(dvals+(i-.5)*width,v,width,color=col,label=criterion.upper())
        ax.set(title=title,xticks=dvals,ylabel="Signal RMSE")
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    # Large extrapolation errors can hide low-order differences on a linear axis.
    future=np.array([r["future_rmse"] for r in rows])
    log_future=bool(np.min(future)>0 and np.max(future)/np.min(future)>50)
    if log_future:
        cax.set_yscale("log");cax.set_ylabel("Signal RMSE (log scale)")
    b.set_ylim(0,1.28*max(r["trend_rmse"] for r in rows))
    b.legend(frameon=False,ncol=2,fontsize=7,loc="upper center")
    cax.set_xlabel("Difference order $d$")
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"beta_forecast.{ext}",dpi=240)
    plt.close(fig)
    put("plot_note.tex",("Panel (c) uses a logarithmic vertical scale." if log_future else "Both RMSE panels use linear vertical scales."))
    return log_future
def render_frozen():
    verify()
    m=json.loads((OUT/"manifest.json").read_text(encoding="utf-8"))
    if m.get("figure_revision")==2:return
    with (OUT/"forecast.csv").open(newline="",encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        for key in ("trend_rmse","future_rmse"):row[key]=float(row[key])
    with (OUT/"forecast_series.csv").open(newline="",encoding="utf-8") as f:
        series=list(csv.DictReader(f))
    x,y,f=(np.asarray([float(r[k]) for r in series]) for k in ("x","observation","signal"))
    paths={(d,c):np.asarray([float(r[f"d{d}_{c}"]) for r in series]) for d in ORDERS for c in CRITERIA}
    m["log_future_axis"]=render(x,f,y,m["training_points"],rows,paths)
    m["figure_revision"]=2
    m["render_source"]=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    for name in ("beta_forecast.pdf","beta_forecast.png","beta_forecast.svg","plot_note.tex"):
        m["hashes"][name]=digest(OUT/name)
    put("manifest.json",json.dumps(m,indent=2))
    verify()
def verify():
    m=json.loads((OUT/"manifest.json").read_text(encoding="utf-8"))
    assert (m["total_points"],m["training_points"],m["future_points"])==(128,89,39)
    assert m["holdout_invariance_verified"]
    for name,h in m["hashes"].items():assert digest(OUT/name)==h,name
    print("Experiment011 verified",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--verify-only",action="store_true");p.add_argument("--render-only",action="store_true");a=p.parse_args()
    if a.render_only:render_frozen()
    elif not a.verify_only:
        if (OUT/"manifest.json").exists():raise RuntimeError("Frozen output exists; use --verify-only")
        with threadpool_limits(limits=1):main()
    verify()
