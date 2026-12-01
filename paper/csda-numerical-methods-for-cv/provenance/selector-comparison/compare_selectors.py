"""Compare selectors on the fixed noisy-sine illustration; not a benchmark."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar

n, d, sigma = 64, 3, 0.4
x = np.linspace(0, 2*np.pi, n)
tau = np.sin(x)
y = tau + sigma*np.random.default_rng(32).normal(size=n)
_, sv, vt = np.linalg.svd(np.diff(np.eye(n), n=d, axis=0), full_matrices=False)
V, rho, z = vt.T, sv**2, vt@y
B = V**2
names = ['CV', 'GCV', 'AICc_RSS', 'BIC_RSS', 'SURE_known_sigma', 'realized_oracle']

def stats(t):
    w = np.zeros_like(rho) if t == -np.inf else (np.ones_like(rho) if t == np.inf else 1/(1+np.exp(-t)/rho))
    v = rho if t == -np.inf else w
    e = V@(w*z)
    rss = np.sum((w*z)**2)
    L = w.sum()
    nu = n-L
    cv = np.mean(((V@(v*z))/(B@v))**2)
    gcv = n*np.sum((v*z)**2)/v.sum()**2
    log_rss = np.log(rss/n) if rss > 0 else -np.inf
    aicc = log_rss+(2*nu+1)/(L-2) if L>2 else np.inf
    bic = log_rss+nu*np.log(n)/n
    sure = rss/n+2*sigma**2*nu/n-sigma**2
    err = np.mean((y-e-tau)**2)
    return np.array([cv,gcv,aicc,bic,sure,err,w.mean(),nu])

T = np.linspace(-25,35,6001)
A = np.array([stats(t) for t in T])
def row(t,k):
    a = stats(t)
    return dict(log_lambda=float(t) if np.isfinite(t) else None,
                penalty=float(np.exp(t)) if t < np.inf else None,
                S=float(a[6]), df=float(a[7]), CV_RMSE=float(np.sqrt(a[0])),
                GCV_RMSE=float(np.sqrt(a[1])), trend_RMSE=float(np.sqrt(a[5])),
                objective=float(a[k]) if np.isfinite(a[k]) else None)
results = {}
for k,name in enumerate(names):
    ix = np.flatnonzero((A[1:-1,k]<A[:-2,k]) & (A[1:-1,k]<A[2:,k]))+1
    ts = [minimize_scalar(lambda t: stats(t)[k], bounds=(T[i-1],T[i+1]), method='bounded', options={'xatol':1e-13}).x for i in ix]
    candidates = [-np.inf,*ts,np.inf]
    best = min(candidates,key=lambda t: stats(t)[k])
    results[name] = dict(selected=row(best,k), local_minima=[row(t,k) for t in ts],
                         status='unattained_infimum_at_zero' if name=='BIC_RSS' else 'best_detected_candidate_and_endpoints')
report = dict(n=n,d=d,mu=0,seed=32,noise_sd=sigma,log_penalty_scan=[-25,35,6001],numpy_version=np.__version__,results=results,
              caveat='Selected illustrative realization. Finite scan is not a global certificate. BIC at zero denotes limit, not an admissible optimum. SURE uses known generating noise variance; realized oracle uses unavailable true signal.')
Path(__file__).with_name('selector_comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
