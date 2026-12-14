"""Restricted-order presentation; add exact d=0 and reuse archived positive orders."""
from pathlib import Path
import csv, hashlib, importlib.util, json, math, platform
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent; OUT=HERE/"outputs"
spec=importlib.util.spec_from_file_location("forecast_style",HERE.parent/"experiment018"/"run.py")
style=importlib.util.module_from_spec(spec);spec.loader.exec_module(style)
from run import Prepared
N=128; n=89; ORDERS=range(4); CRITERIA=("cv","gcv","sure"); SIGMA2=.25
def read(path):
    with path.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def verify_manifest(folder):
    m=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,h in m["hashes"].items():
        b=(folder/name).read_bytes()
        assert h in (hashlib.sha256(b).hexdigest(),hashlib.sha256(b.replace(b"\r\n",b"\n")).hexdigest()),name
def zero(y,c):
    """D0=I, empirical mean; flat CV/GCV, analytic SURE."""
    mu=y.mean();m=len(y);rss=np.sum((y-mu)**2)
    if c=="sure":
        s=min(1.,SIGMA2*(m-1)/rss) if rss>0 else 1.
        score=s*s*rss/m+SIGMA2*(1-2*s*(m-1)/m)
    else:
        s=1.;score=m*rss/(m-1)**2
    return float(mu),float(score),float(s),float(s/(1-s)) if s<1 else math.inf,(1-s)*y+s*mu
def verify_zero(y):
    m=len(y);mu=y.mean();rss=np.sum((y-mu)**2);fold=(y.sum()-y)/(m-1)
    cv=np.mean((y-fold)**2)
    for s in (.1,.5,.9,1.):
        T=(1-s)*np.eye(m)+s*np.ones((m,m))/m
        e=y-T@y
        gcv=np.mean(e**2)/(1-np.trace(T)/m)**2
        np.testing.assert_allclose(cv,gcv,rtol=1e-12)
        np.testing.assert_allclose(Prepared(y,0).evaluate(np.full(m,s),"cv")[0],cv,rtol=1e-12)
        np.testing.assert_allclose(Prepared(y,0).evaluate(np.full(m,s),"gcv")[0],gcv,rtol=1e-12)
        np.testing.assert_allclose(Prepared(y,0).evaluate(np.full(m,s),"sure")[0],np.mean(e**2)+SIGMA2*(2*np.trace(T)/m-1),rtol=1e-12,atol=1e-12)
    _,v,s,_,_=zero(y,"sure")
    np.testing.assert_allclose(v,s*s*rss/m+SIGMA2*(1-2*s*(m-1)/m))
    grid=np.linspace(0,1,10001)
    assert v<=np.min(grid**2*rss/m+SIGMA2*(1-2*grid*(m-1)/m))+1e-12
def plot(signal,x,f,y,paths,rows):
    # Same 1+2 layout as Experiment018; only the four displayed orders change.
    plt=style.plt
    fig=plt.figure(figsize=(7.15,3.6),layout="constrained")
    gs=fig.add_gridspec(2,2,width_ratios=[1.42,1])
    a=fig.add_subplot(gs[:,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,1])
    style.pathpanel(a,x,f,y,paths,"cv",True)
    a.set_title("(a) CV-selected fits (zoom)")
    a.legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    for ax,key,title in [(b,"history_rmse","(b) Historical RMSE"),(cax,"future_rmse","(c) Future RMSE")]:
        for i,(c,col) in enumerate(zip(CRITERIA,style.COLORS)):
            ax.bar(np.arange(4)+(i-1)*.25,[r[key] for r in rows if r["criterion"]==c],.25,color=col,label=c.upper())
        ax.set(title=title,xticks=np.arange(4),ylabel="Signal RMSE",xlim=(-.55,3.55))
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    cax.set_yscale("log");cax.set_ylabel("Signal RMSE (log scale)")
    cax.yaxis.set_minor_locator(style.NullLocator())
    b.set_ylim(0,1.28*max(r["history_rmse"] for r in rows))
    b.legend(frameon=False,ncol=3,fontsize=7,loc="upper center")
    cax.set_xlabel("Difference order $d$")
    style.save(fig,f"{signal}_forecast")
    fig,axes=plt.subplots(1,3,figsize=(9.5,3.5),layout="constrained",sharey=True)
    for ax,c in zip(axes,CRITERIA):
        style.pathpanel(ax,x,f,y,paths,c,False);ax.set_title(c.upper())
        if ax is not axes[0]:ax.set_ylabel("")
    axes[0].legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    axes[0].set_ylabel("Value (symmetric log scale)")
    style.save(fig,f"{signal}_full_range")
def main():
    OUT.mkdir(exist_ok=False);style.OUT=OUT;style.ORDERS=ORDERS
    style.plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    allrows=[];long=[];selected=[];checks=[]
    with threadpool_limits(limits=1):
        for signal,exp in (("linear","018"),("beta","018"),("quadratic","019")):
            folder=HERE.parent/f"experiment{exp}"/"outputs";verify_manifest(folder)
            source=read(folder/f"{signal}_forecast_series.csv")
            x=np.array([float(r["x"]) for r in source]);f=np.array([float(r["signal"]) for r in source]);y=np.array([float(r["observation"]) for r in source])
            verify_zero(y[:n])
            ref={(int(r["d"]),r["criterion"]):r for r in read(folder/"forecast.csv") if r["signal"]==signal and 1<=int(r["d"])<=3}
            alt=y.copy();alt[n:]+=12345
            rows=[];paths={}
            for d in ORDERS:
                for c in CRITERIA:
                    if d==0:
                        mu,score,s,lam,fit=zero(y[:n],c)
                        path=np.r_[fit,np.repeat(mu,N-n)]
                        other=zero(alt[:n],c);np.testing.assert_allclose(np.r_[other[4],np.repeat(other[0],N-n)],path,rtol=0,atol=0)
                    else:
                        old=ref[d,c];mu,score,s,lam=(float(old[key]) for key in ("mu","score","s","lambda_"))
                        path=np.array([float(r[f"d{d}_{c}"]) for r in source])
                        np.testing.assert_allclose(mu,np.diff(y[:n],n=d).mean(),rtol=1e-10,atol=1e-12)
                        np.testing.assert_allclose(np.diff(path[n-1:],n=d),mu,rtol=0,atol=5e-8)
                    row=dict(signal=signal,d=d,criterion=c,mu=mu,score=score,s=s,lambda_=lam,history_rmse=float(np.sqrt(np.mean((path[:n]-f[:n])**2))),future_rmse=float(np.sqrt(np.mean((path[n:]-f[n:])**2))))
                    if d>0:
                        for key in ("history_rmse","future_rmse"):np.testing.assert_allclose(row[key],float(old[key]),rtol=1e-10,atol=1e-12)
                    rows.append(row);paths[d,c]=path
                    checks.append(dict(signal=signal,d=d,criterion=c,check="analytic zero-order and holdout invariance" if d==0 else "frozen archive parity and reference constraint"))
                    for i,v in enumerate(path):
                        long.append(dict(signal=signal,d=d,criterion=c,mu=mu,t=i+1,x=x[i],region="historical" if i<n else "future",latent=f[i],observation=y[i],fit_or_forecast=v))
            allrows.extend(rows)
            for c in CRITERIA:selected.append(min((r for r in rows if r["criterion"]==c),key=lambda r:r["score"]))
            style.write(f"{signal}_forecast_series.csv",[dict(t=i+1,x=x[i],signal=f[i],observation=y[i],region="historical" if i<n else "future",**{f"d{d}_{c}":paths[d,c][i] for d in ORDERS for c in CRITERIA}) for i in range(N)])
            plot(signal,x,f,y,paths,rows)
    assert len(allrows)==36 and len(long)==4608 and len(selected)==9
    for name,rows in (("forecast.csv",allrows),("forecast_series_long.csv",long),("selected.csv",selected),("checks.csv",checks)):style.write(name,rows)
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment020",orders=list(ORDERS),paths=36,points=4608,reused_positive_order_paths=27,new_zero_order_paths=9,python=platform.python_version(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}),indent=2)+"\n")
    print("36 paths, 9 new analytic zero-order fits; 27 preserved positive-order paths.",flush=True)
if __name__=="__main__":main()
