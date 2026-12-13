"""Experiment016: data-derived reference; frozen historical runs untouched."""
import csv
from pathlib import Path
import numpy as np
from scipy.linalg import svd
from scipy.special import expit
from scipy.stats import beta
from scipy.optimize import minimize_scalar
from threadpoolctl import threadpool_limits

OUT = Path(__file__).resolve().parent / 'outputs'

class Prepared:
    def __init__(self, y, d):
        self.y, self.d = np.asarray(y), d
        n = len(y)
        self.D = np.diff(np.eye(n), n=d, axis=0)
        U, sig, vt = svd(self.D, full_matrices=False, lapack_driver='gesvd')
        self.V, self.rho = vt.T, sig**2
        self.B = self.V**2
        self.g = U.sum(axis=0)/sig
        self.gamma = U.sum(axis=0)**2/(n-d)
        diff = self.D @ y
        self.mu = float(np.mean(diff))
        # Keep grid; estimate the reference only from stencils not touching i.
        valid = self.D == 0
        if np.any(valid.sum(axis=0) == 0):
            raise ValueError('No complete stencil in a deletion fold')
        self.fold_mu = (valid.T @ diff)/valid.sum(axis=0)
        self.z = vt @ y - self.mu*self.g

    def evaluate(self, w, criterion):
        w = np.asarray(w)
        if w.ndim == 1:
            w = w[:, None]
        e = self.V @ (w*self.z[:, None])
        n = len(self.y)
        if criterion == 'cv':
            k = self.V @ (w*self.g[:, None])
            q = (e + (self.mu-self.fold_mu)[:, None]*k)/(self.B @ w)
            return np.mean(q*q, axis=0)
        removed = (1-self.gamma) @ w
        rss = np.sum(e*e, axis=0)
        if criterion == 'gcv':
            return n*rss/removed**2
        if criterion == 'sure':
            return rss/n + .25*(1-2*removed/n)
        raise ValueError(criterion)

    def select(self, criterion):
        ts = np.linspace(-25, 35, 6001)
        def weights(t): return expit(np.log(self.rho)+t)
        def score(t): return float(self.evaluate(weights(t), criterion)[0])
        scores = np.concatenate([self.evaluate(expit(np.log(self.rho)[:, None]+t), criterion) for t in np.array_split(ts, 24)])
        candidates = [(float(scores[0]), weights(ts[0]), ts[0]), (float(scores[-1]), weights(ts[-1]), ts[-1])]
        for i in np.flatnonzero((scores[1:-1]<scores[:-2]) & (scores[1:-1]<scores[2:]))+1:
            result = minimize_scalar(score, bounds=(ts[i-1], ts[i+1]), method='bounded')
            candidates.extend([(float(scores[i]), weights(ts[i]), ts[i]), (float(result.fun), weights(result.x), result.x)])
        zero_score = .25 if criterion == 'sure' else float(self.evaluate(self.rho/self.rho.max(), criterion)[0])
        ones = np.ones_like(self.rho)
        candidates.extend([(zero_score, np.zeros_like(ones), -np.inf), (float(self.evaluate(ones, criterion)[0]), ones, np.inf)])
        val,w,t = min(candidates, key=lambda a:a[0])
        return val, float(w.mean()), float(np.exp(t)), self.y-self.V@(w*self.z)

def continuation(fit, d, mu, k, window=8):
    # Fit an anchored degree-(d-1) correction after subtracting mu*u^d/d!.
    # In sample-step coordinates this particular polynomial has Delta^d=mu.
    import math
    u = np.arange(1-window,1,dtype=float); future = np.arange(1,k+1,dtype=float)
    p = mu*u**d/math.factorial(d); pf = mu*future**d/math.factorial(d)
    if d == 1: return fit[-1]+pf
    X = (u[:,None]/(window-1))**np.arange(1,d)
    Xf = (future[:,None]/(window-1))**np.arange(1,d)
    coef = np.linalg.lstsq(X, fit[-window:]-fit[-1]-p, rcond=None)[0]
    return fit[-1]+pf+Xf@coef

def verify():
    count=0
    for d in range(1,7):
        y=np.random.default_rng(100+d).normal(size=18)
        p=Prepared(y,d); D=p.D; Q=D.T@D; a=D.mean(axis=0)
        for lam in (.02,1.,100.):
            w=lam*p.rho/(1+lam*p.rho)
            H=np.linalg.solve(np.eye(len(y))+lam*Q,np.eye(len(y)))
            k=lam*H@D.T@np.ones(len(D)); T=H+np.outer(k,a)
            e=y-T@y
            np.testing.assert_allclose(y-p.V@(w*p.z), T@y, rtol=1e-6, atol=1e-7)
            errors=[]
            for i in range(len(y)):
                mask=np.ones(len(y)); mask[i]=0
                valid=D[:,i]==0
                mu=(D[valid]@y).mean()
                fit=np.linalg.solve(np.diag(mask)+lam*Q,mask*y+lam*mu*D.T@np.ones(len(D)))
                errors.append((y[i]-fit[i])**2)
            np.testing.assert_allclose(p.evaluate(w,'cv')[0],np.mean(errors),rtol=1e-6,atol=1e-7)
            np.testing.assert_allclose(p.evaluate(w,'gcv')[0],np.mean(e**2)/(1-np.trace(T)/len(y))**2,rtol=1e-6,atol=1e-7)
            np.testing.assert_allclose(p.evaluate(w,'sure')[0],np.mean(e**2)+.25*(2*np.trace(T)/len(y)-1),rtol=1e-6,atol=1e-7)
            count+=1
    return count

def main():
    OUT.mkdir(exist_ok=True)
    rows=[]
    with threadpool_limits(limits=1):
        print('validated cases:',verify())
        for signal in ('linear','beta'):
            x=np.linspace(0,1,128)
            f=4*x if signal=='linear' else .6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)
            y=f+.5*np.random.default_rng(32).normal(size=len(x)); n=89
            for d in range(1,7):
                p=Prepared(y[:n],d)
                for c in ('cv','gcv','sure'):
                    score,s,lam,fit=p.select(c)
                    future=continuation(fit,d,p.mu,len(x)-n)
                    rows.append(dict(signal=signal,d=d,criterion=c,mu=p.mu,score=score,s=s,lambda_=lam,history_rmse=np.sqrt(np.mean((fit-f[:n])**2)),future_rmse=np.sqrt(np.mean((future-f[n:])**2))))
    with (OUT/'forecast.csv').open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    for signal in ('linear','beta'):
        for c in ('cv','gcv','sure'):
            print(min((r for r in rows if r['signal']==signal and r['criterion']==c),key=lambda r:r['score']))

if __name__=='__main__': main()
