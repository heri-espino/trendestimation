"""Reproduce preliminary dense vs spectral smoothness inversion on a local machine."""
import numpy as np, scipy, time, platform, sys
from scipy.linalg import inv, svdvals
from scipy.optimize import brentq
from scipy.special import expit, logit
from threadpoolctl import threadpool_limits, threadpool_info
from pathlib import Path
import json,csv
rows=[]; points=[]
with threadpool_limits(limits=1):
    d=3
    a=np.diff(np.eye(16),n=d,axis=0);inv(np.eye(16)+a.T@a);svdvals(a)
    for n in [64,128,256,512]:
        for rep in range(3):
            for method in (['dense','spectral'] if rep%2==0 else ['spectral','dense']):
                t=time.perf_counter()
                a=np.diff(np.eye(n),n=d,axis=0)
                if method=='dense':
                    q=a.T@a;eye=np.eye(n)
                    def evaluate(u):return (n-np.trace(inv(eye+np.exp(u)*q,check_finite=False)))/(n-d)
                else:
                    lr=np.log(svdvals(a,check_finite=False)**2)
                    def evaluate(u):return np.mean(expit(u+lr))
                prep=time.perf_counter()-t
                t=time.perf_counter(); calls=[0];errors=[]
                for j in range(1,101):
                    s=j/101
                    lo=logit(s)-d*np.log(4)-2
                    hi=logit(s)+2*d*np.log(n)+2
                    def f(u):
                        calls[0]+=1
                        return float(evaluate(u)-s)
                    try:
                        u=brentq(f,lo,hi,xtol=1e-12,rtol=1e-14)
                        err=abs(float(evaluate(u))-s);errors.append(err)
                        points.append(dict(n=n,repeat=rep,method=method,j=j,s=s,loglambda=u,self_error=err,status='ok'))
                    except Exception as exc:
                        points.append(dict(n=n,repeat=rep,method=method,j=j,s=s,loglambda=None,self_error=None,status=str(exc)))
                elapsed=time.perf_counter()-t
                rows.append(dict(n=n,repeat=rep,method=method,prep_ms=prep*1e3,inversion_ms=elapsed*1e3,total_ms=(prep+elapsed)*1e3,calls=calls[0],failures=100-len(errors),max_self_error=max(errors,default=float('nan'))))
        print(n,[(m,round(np.median([r['total_ms'] for r in rows if r['n']==n and r['method']==m]),3)) for m in ['dense','spectral']],flush=True)
    for n in [64,128,256,512]:
        lr=np.log(svdvals(np.diff(np.eye(n),n=d,axis=0))**2)
        for p in points:
            if p['n']==n:p['spectral_check_error']=abs(float(np.mean(expit(p['loglambda']+lr)))-p['s']) if p['status']=='ok' else None
    meta=dict(python=sys.version,platform=platform.platform(),numpy=np.__version__,scipy=scipy.__version__,threadpools=threadpool_info(),d=3,targets=100,repeats=3,host_note='Record actual machine separately; original pilot ran on local Linux, not PC08')
out=Path(__file__).resolve().parent/"outputs"
out.mkdir(exist_ok=False) # Never overwrite existing results.
for name,records in [('raw_timings.csv',rows),('inverse_points.csv',points)]:
    with (out/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]))
        writer.writeheader();writer.writerows(records)
(out/'environment.json').write_text(json.dumps(meta,indent=2))
