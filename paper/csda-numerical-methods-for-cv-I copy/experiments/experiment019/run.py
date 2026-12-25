"""Quadratic extension of Experiment018 with identical noise and forecast protocol."""
import csv, hashlib, importlib.util, json, platform, sys
from pathlib import Path
import numpy as np
import scipy
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
spec=importlib.util.spec_from_file_location("forecast_plotting",HERE.parent/"experiment018"/"run.py")
style=importlib.util.module_from_spec(spec);spec.loader.exec_module(style)
from run import Prepared, continuation, verify
N=128; n=89; SEED=32; ORDERS=range(1,7); CRITERIA=("cv","gcv","sure")
def main():
    OUT.mkdir(exist_ok=False)
    style.OUT=OUT
    style.plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    x=np.linspace(0,1,N);f=4*x**2
    y=f+.5*np.random.default_rng(SEED).normal(size=N)
    # Verify common noise against the archived linear observations.
    with (HERE.parent/"experiment018"/"outputs"/"linear_forecast_series.csv").open(newline="",encoding="utf-8") as file:
        prior=list(csv.DictReader(file))
    np.testing.assert_allclose(y-f,[float(row["observation"])-float(row["signal"]) for row in prior],rtol=0,atol=1e-12)
    rows=[];paths={};long=[];checks=[]
    alt=y.copy();alt[n:]+=12345
    with threadpool_limits(limits=1):
        assert verify()==18
        for d in ORDERS:
            p=Prepared(y[:n],d);pa=Prepared(alt[:n],d)
            true_mu=float(np.diff(f[:n],n=d).mean())
            np.testing.assert_allclose(p.mu,np.diff(y[:n],n=d).mean(),rtol=1e-10,atol=1e-12)
            for c in CRITERIA:
                score,s,lam,fit=p.select(c);future=continuation(fit,d,p.mu,N-n)
                score2,s2,lam2,fit2=pa.select(c)
                np.testing.assert_allclose(np.r_[score,s,lam,fit,future],np.r_[score2,s2,lam2,fit2,continuation(fit2,d,pa.mu,N-n)],rtol=0,atol=1e-11)
                np.testing.assert_allclose(np.diff(np.r_[fit[-1],future],n=d),p.mu,rtol=0,atol=5e-8)
                path=np.r_[fit,future];paths[d,c]=path
                row=dict(signal="quadratic",d=d,criterion=c,mu=p.mu,true_mu=true_mu,score=score,s=s,lambda_=lam,history_rmse=float(np.sqrt(np.mean((fit-f[:n])**2))),future_rmse=float(np.sqrt(np.mean((future-f[n:])**2))))
                rows.append(row);checks.append(dict(d=d,criterion=c,holdout_invariant=True,reference_constraint_verified=True))
                for i,val in enumerate(path):
                    long.append(dict(d=d,criterion=c,mu=p.mu,t=i+1,x=x[i],region="historical" if i<n else "future",latent=f[i],observation=y[i],fit_or_forecast=val))
    # Training-only quadratic OLS baseline, not used in selection.
    coef=np.polyfit(x[:n],y[:n],2);ols=np.polyval(coef,x)
    baseline=dict(coefficients=coef.tolist(),history_rmse=float(np.sqrt(np.mean((ols[:n]-f[:n])**2))),future_rmse=float(np.sqrt(np.mean((ols[n:]-f[n:])**2))))
    wide=[dict(t=i+1,x=x[i],signal=f[i],observation=y[i],region="historical" if i<n else "future",ols=ols[i],**{f"d{d}_{c}":paths[d,c][i] for d in ORDERS for c in CRITERIA}) for i in range(N)]
    selected=[min((r for r in rows if r["criterion"]==c),key=lambda r:r["score"]) for c in CRITERIA]
    assert len(rows)==18 and len(long)==2304
    style.write("forecast.csv",rows);style.write("forecast_series_long.csv",long);style.write("quadratic_forecast_series.csv",wide);style.write("selected.csv",selected);style.write("checks.csv",checks)
    (OUT/"baseline.json").write_text(json.dumps(baseline,indent=2)+"\n")
    style.plot("quadratic",x,f,y,paths,rows)
    # Generate text from results rather than assuming the degree-matched model wins.
    parts=[f"{r['criterion'].upper()} selects $d={r['d']}$ (future signal RMSE {r['future_rmse']:.4g})" for r in selected]
    r2=next(r for r in rows if r["d"]==2 and r["criterion"]=="cv")
    text=(f"For the quadratic signal, the true second difference is $8/127^2$ (approximately {8/127**2:.6f}), whereas the empirical second-order reference is {r2['mu']:.6f}. "
          +"; ".join(parts)+f". A training-only quadratic least-squares baseline gives future signal RMSE {baseline['future_rmse']:.4g}. "
          +"These are single-realization diagnostics, not a test of selector superiority or an assertion that the generating polynomial degree must be selected.\n")
    (OUT/"findings.tex").write_text(text,encoding="utf-8")
    manifest=dict(experiment="Experiment019",source="Experiment018 protocol",signal="4*x**2",seed=SEED,n_total=N,n_train=n,n_future=N-n,sigma=.5,paths=18,points=len(long),holdout_checks=18,reference_checks=18,dense_cases=18,common_noise_verified=True,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,matplotlib=style.matplotlib.__version__,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(text,flush=True)
if __name__=="__main__":main()
