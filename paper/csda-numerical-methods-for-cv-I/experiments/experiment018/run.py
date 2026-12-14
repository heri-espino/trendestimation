"""Reproduce Experiment016 forecasts; export complete paths and publication plots."""
from pathlib import Path
import csv, json, hashlib, sys, platform
import numpy as np
import scipy
from scipy.stats import beta
from threadpoolctl import threadpool_limits
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator
HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
sys.path.insert(0,str(HERE.parent/"experiment016"))
from run import Prepared, continuation
N=128; n=89; SEED=32; CUTOFF=.7
ORDERS=range(1,7); CRITERIA=("cv","gcv","sure")
COLORS=("#0072B2","#009E73","#CC79A7")
def write(name,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def save(fig,name):
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=240)
    plt.close(fig)
def pathpanel(ax,x,f,y,paths,criterion,zoom):
    ax.axvspan(CUTOFF,1,color="#dddddd",alpha=.5)
    ax.scatter(x[:n],y[:n],s=8,color="#999999",alpha=.8)
    ax.scatter(x[n:],y[n:],s=9,facecolors="none",edgecolors="#777777",linewidths=.6)
    ax.plot(x,f,"k--",label="Signal",lw=1.4,zorder=4)
    for d in ORDERS:ax.plot(x,paths[d,criterion],label=f"$d={d}$",lw=1)
    ax.set(xlim=(0,1),xlabel="$x$",ylabel="Value")
    if zoom:
        ax.set_ylim(-1,6 if f[-1]==4 else max(5,np.ceil(y.max()+.5)))
    else:
        ax.set_yscale("symlog",linthresh=1)
        ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y",alpha=.12);ax.set_axisbelow(True)
def plot(signal,x,f,y,paths,rows):
    # Match the original Experiment013 1+2 panel layout and linear zoom.
    fig=plt.figure(figsize=(7.15,3.6),layout="constrained")
    gs=fig.add_gridspec(2,2,width_ratios=[1.42,1])
    a=fig.add_subplot(gs[:,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,1])
    pathpanel(a,x,f,y,paths,"cv",True)
    a.set_title("(a) CV-selected fits (zoom)")
    a.legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    for ax,key,title in [(b,"history_rmse","(b) Historical RMSE"),(cax,"future_rmse","(c) Future RMSE")]:
        for i,(c,col) in enumerate(zip(CRITERIA,COLORS)):
            ax.bar(np.arange(1,7)+(i-1)*.25,[r[key] for r in rows if r["criterion"]==c],.25,color=col,label=c.upper())
        ax.set(title=title,xticks=np.arange(1,7),ylabel="Signal RMSE")
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    cax.set_yscale("log");cax.set_ylabel("Signal RMSE (log scale)");cax.yaxis.set_minor_locator(NullLocator())
    b.set_ylim(0,1.28*max(r["history_rmse"] for r in rows))
    b.legend(frameon=False,ncol=3,fontsize=7,loc="upper center")
    cax.set_xlabel("Difference order $d$")
    save(fig,f"{signal}_forecast")
    # Full-scale paths for all selectors, including large high-order forecasts.
    fig,axes=plt.subplots(1,3,figsize=(9.5,3.5),layout="constrained",sharey=True)
    for ax,c in zip(axes,CRITERIA):
        pathpanel(ax,x,f,y,paths,c,False);ax.set_title(c.upper())
        if ax is not axes[0]:ax.set_ylabel("")
    axes[0].legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    axes[0].set_ylabel("Value (symmetric log scale)")
    save(fig,f"{signal}_full_range")
    # Readable selected-order forecasts without masking competing order results.
    fig,ax=plt.subplots(figsize=(7.15,3.35),layout="constrained")
    ax.axvspan(CUTOFF,1,color="#dddddd",alpha=.5)
    ax.scatter(x[:n],y[:n],s=8,color="#999999",alpha=.8,label="Training observations")
    ax.scatter(x[n:],y[n:],s=9,facecolors="none",edgecolors="#777777",linewidths=.6,label="Held-out observations")
    ax.plot(x,f,"k--",label="Signal",lw=1.4)
    for c,col in zip(CRITERIA,COLORS):
        best=min((r for r in rows if r["criterion"]==c),key=lambda r:r["score"])
        d=best["d"];ax.plot(x,paths[d,c],color=col,lw=1.5,label=f"{c.upper()}, $d={d}$")
    ax.set(xlim=(0,1),xlabel="$x$",ylabel="Value")
    ax.legend(ncol=2,fontsize=8,frameon=False);ax.grid(axis="y",alpha=.15)
    save(fig,f"{signal}_selected")
def main():
    OUT.mkdir(exist_ok=False)
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    refpath=HERE.parent/"experiment016"/"outputs"/"forecast.csv"
    with refpath.open(newline="",encoding="utf-8") as f:
        ref={(r["signal"],int(r["d"]),r["criterion"]):r for r in csv.DictReader(f)}
    allrows=[];long=[];selected=[];checks=[]
    with threadpool_limits(limits=1):
        for signal in ("linear","beta"):
            x=np.linspace(0,1,N);f=4*x if signal=="linear" else .6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)
            y=f+.5*np.random.default_rng(SEED).normal(size=N)
            rows=[];paths={}
            alt=y.copy();alt[n:]+=12345
            for d in ORDERS:
                p=Prepared(y[:n],d);pa=Prepared(alt[:n],d)
                np.testing.assert_allclose(p.mu,np.diff(y[:n],n=d).mean(),rtol=1e-10,atol=1e-12)
                for c in CRITERIA:
                    score,s,lam,fit=p.select(c);future=continuation(fit,d,p.mu,N-n)
                    score2,s2,lam2,fit2=pa.select(c)
                    np.testing.assert_allclose(np.r_[score,s,lam,fit,future],np.r_[score2,s2,lam2,fit2,continuation(fit2,d,pa.mu,N-n)],rtol=0,atol=1e-11)
                    # Polynomial continuation satisfies the reference on forecast-only stencils.
                    np.testing.assert_allclose(np.diff(np.r_[fit[-1],future],n=d),p.mu,rtol=0,atol=5e-8)
                    path=np.r_[fit,future];paths[d,c]=path
                    row=dict(signal=signal,d=d,criterion=c,mu=p.mu,score=score,s=s,lambda_=lam,history_rmse=float(np.sqrt(np.mean((fit-f[:n])**2))),future_rmse=float(np.sqrt(np.mean((future-f[n:])**2))))
                    old=ref[signal,d,c]
                    for key in ("mu","score","s","lambda_","history_rmse","future_rmse"):
                        np.testing.assert_allclose(row[key],float(old[key]),rtol=2e-4 if key=="lambda_" else 2e-5,atol=2e-7,err_msg=str((signal,d,c,key)))
                    rows.append(row);checks.append(dict(signal=signal,d=d,criterion=c,holdout_invariant=True,reference_constraint_verified=True,archive_parity=True))
                    for i,val in enumerate(path):
                        long.append(dict(signal=signal,d=d,criterion=c,mu=p.mu,t=i+1,x=x[i],region="historical" if i<n else "future",latent=f[i],observation=y[i],fit_or_forecast=val))
            allrows.extend(rows)
            wide=[dict(t=i+1,x=x[i],signal=f[i],observation=y[i],region="historical" if i<n else "future",**{f"d{d}_{c}":paths[d,c][i] for d in ORDERS for c in CRITERIA}) for i in range(N)]
            write(f"{signal}_forecast_series.csv",wide)
            for c in CRITERIA:selected.append(min((r for r in rows if r["criterion"]==c),key=lambda r:r["score"]))
            plot(signal,x,f,y,paths,rows)
    assert len(allrows)==36 and len(long)==4608 and len(checks)==36
    write("forecast.csv",allrows);write("forecast_series_long.csv",long);write("selected.csv",selected);write("checks.csv",checks)
    manifest=dict(experiment="Experiment018",source="Experiment016",seed=SEED,n_total=N,n_train=n,n_future=N-n,window=8,criteria=CRITERIA,reference="mean of training differences",paths=36,points=len(long),holdout_checks=36,reference_checks=36,archive_parity_checks=36,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("36 paths, 4608 points, all checks passed.",flush=True)
if __name__=="__main__":main()
