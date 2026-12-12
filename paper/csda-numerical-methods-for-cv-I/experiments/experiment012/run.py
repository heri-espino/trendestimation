"""Paired linear-trend counterpart to CSDA I Experiment011; no old runs modified."""
from pathlib import Path
import csv, json, hashlib, platform
import numpy as np
import scipy
from scipy.linalg import svd
from scipy.special import expit
from scipy.optimize import minimize_scalar
from threadpoolctl import threadpool_limits
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

N, CUTOFF, SEED, WINDOW = 128, .7, 32, 8
ORDERS, CRITERIA = range(1,7), ('cv','gcv')
OUT = Path(__file__).resolve().parent / 'outputs'

def select(y,d,c):
    n=len(y)
    _,s,vt=svd(np.diff(np.eye(n),n=d,axis=0),full_matrices=False,lapack_driver='gesvd')
    rho=s*s; V=np.ascontiguousarray(vt.T); B=V**2; z=V.T@y
    def evaluate(w):
        wz=w*z; e=V@wz
        score=np.mean((e/(B@w))**2) if c=='cv' else n*(wz@wz)/w.sum()**2
        return float(score),y-e,float(w.mean())
    ts=np.linspace(-25,35,6001); w=expit(np.log(rho)[:,None]+ts)
    wz=w*z[:,None]; e=V@wz
    scores=np.mean((e/(B@w))**2,axis=0) if c=='cv' else n*np.sum(wz*wz,axis=0)/w.sum(axis=0)**2
    candidates=[]
    def add(t,kind):
        a,h,s=evaluate(expit(np.log(rho)+t)); candidates.append((a,h,s,float(np.exp(t)),kind))
    for i in (0,len(ts)-1): add(ts[i],'grid')
    for i in np.flatnonzero((scores[1:-1]<scores[:-2])&(scores[1:-1]<scores[2:]))+1:
        r=minimize_scalar(lambda t:evaluate(expit(np.log(rho)+t))[0],bounds=(ts[i-1],ts[i+1]),method='bounded'); add(r.x,'refined')
    a,_,_=evaluate(rho/rho.max()); candidates.append((a,y.copy(),0.,0.,'endpoint'))
    a,h,_=evaluate(np.ones_like(rho)); candidates.append((a,h,1.,float('inf'),'endpoint'))
    return min(candidates,key=lambda t:t[0])

def continuation(h,d,k):
    u=np.arange(-(WINDOW-1),1)/(WINDOW-1); up=np.arange(1,k+1)/(WINDOW-1)
    if d==1:return np.repeat(h[-1],k)
    co=np.linalg.lstsq(np.column_stack([u**j for j in range(1,d)]),h[-WINDOW:]-h[-1],rcond=None)[0]
    return h[-1]+np.column_stack([up**j for j in range(1,d)])@co

def write(name,rows):
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    OUT.mkdir(exist_ok=True)
    x=np.linspace(0,1,N); f=4*x; y=f+.5*np.random.default_rng(SEED).normal(size=N)
    n=int(np.sum(x<=CUTOFF)); k=N-n; assert (n,k)==(89,39)
    rows=[]; paths={}
    for d in ORDERS:
        for c in CRITERIA:
            score,h,s,lam,kind=select(y[:n],d,c); p=continuation(h,d,k)
            paths[d,c]=np.r_[h,p]
            alt=y.copy(); alt[n:]+=12345
            _,ha,_,_,_=select(alt[:n],d,c)
            np.testing.assert_allclose(np.r_[ha,continuation(ha,d,k)],paths[d,c],rtol=0,atol=1e-11)
            rows.append(dict(d=d,criterion=c,score=score,smoothness=s,lambda_=lam,selection=kind,trend_rmse=float(np.sqrt(np.mean((h-f[:n])**2))),future_rmse=float(np.sqrt(np.mean((p-f[n:])**2)))))
    # A separate training-only OLS baseline; no use in selecting d or lambda.
    ols=np.polyval(np.polyfit(x[:n],y[:n],1),x)
    baseline=dict(trend_rmse=float(np.sqrt(np.mean((ols[:n]-f[:n])**2))),future_rmse=float(np.sqrt(np.mean((ols[n:]-f[n:])**2))))
    write('forecast.csv',rows)
    write('forecast_series.csv',[dict(x=x[i],signal=f[i],observation=y[i],region='historical' if i<n else 'future',ols=ols[i],**{f'd{d}_{c}':paths[d,c][i] for d in ORDERS for c in CRITERIA}) for i in range(N)])
    (OUT/'baseline.json').write_text(json.dumps(baseline,indent=2)+'\n')
    plt.rcParams.update({'font.family':'STIXGeneral','mathtext.fontset':'stix','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
    fig=plt.figure(figsize=(7.15,3.6),layout='constrained'); gs=fig.add_gridspec(2,2,width_ratios=[1.42,1]); a=fig.add_subplot(gs[:,0]); b=fig.add_subplot(gs[0,1]); cax=fig.add_subplot(gs[1,1])
    a.axvspan(CUTOFF,1,color='#dddddd',alpha=.5); a.scatter(x[:n],y[:n],s=8,color='#999999',alpha=.8); a.scatter(x[n:],y[n:],s=9,facecolors='none',edgecolors='#777777',linewidths=.6); a.plot(x,f,'k--',label='Signal',lw=1.4,zorder=4)
    for d in ORDERS:a.plot(x,paths[d,'cv'],label=f'$d={d}$',lw=1)
    a.set(xlabel='$x$',ylabel='Value',title='(a) CV-selected fits',ylim=(-1,6),xlim=(0,1)); a.legend(ncol=2,fontsize=7,frameon=False,loc='upper left')
    for ax,key,title in [(b,'trend_rmse','(b) Historical RMSE'),(cax,'future_rmse','(c) Future RMSE')]:
        for i,(c,col) in enumerate(zip(CRITERIA,('#0072B2','#009E73'))):ax.bar(np.arange(1,7)+(i-.5)*.36,[r[key] for r in rows if r['criterion']==c],.36,color=col,label=c.upper())
        ax.set(title=title,xticks=np.arange(1,7),ylabel='Signal RMSE'); ax.grid(axis='y',alpha=.18); ax.set_axisbelow(True)
    future=np.array([r['future_rmse'] for r in rows]); log=bool(future.min()>0 and future.max()/future.min()>50)
    if log:cax.set_yscale('log');cax.set_ylabel('Signal RMSE (log scale)')
    b.set_ylim(0,1.28*max(r['trend_rmse'] for r in rows)); b.legend(frameon=False,ncol=2,fontsize=7,loc='upper center'); cax.set_xlabel('Difference order $d$')
    for ext in ('pdf','png','svg'):fig.savefig(OUT/f'linear_forecast.{ext}',dpi=240)
    plt.close(fig)
    findings=[]
    for c in CRITERIA:
        rr=[r for r in rows if r['criterion']==c]; best=min(rr,key=lambda r:r['score']); fut=min(rr,key=lambda r:r['future_rmse'])
        findings.append(f"{c.upper()} selects $d={best['d']}$ (future signal RMSE {best['future_rmse']:.4g}); the smallest observed future RMSE is {fut['future_rmse']:.4g} at $d={fut['d']}$." )
    (OUT/'forecast_findings.tex').write_text(' '.join(findings)+' These are single-realization diagnostics.\n')
    (OUT/'manifest.json').write_text(json.dumps(dict(experiment='Experiment012',signal='4*x, adapted Eq. 23',seed=SEED,sigma=.5,n_total=N,n_train=n,n_future=k,cutoff=CUTOFF,window=WINDOW,log_future_axis=log,holdout_invariance_verified=True,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,matplotlib=matplotlib.__version__,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name!='manifest.json'}),indent=2)+'\n')
    print((OUT/'forecast.csv').read_text()); print(baseline)

if __name__=='__main__':
    if (OUT/'manifest.json').exists():raise RuntimeError('Frozen outputs exist; use a fresh copy to reproduce.')
    with threadpool_limits(limits=1):main()
