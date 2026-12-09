"""Paper-local weighted PLS, fixed positive diagonal fidelity."""
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize_scalar, brentq

NAMES=("CV_raw","CV_weighted","GCV","SURE_raw","SURE_weighted","SURE_plugin","AICc","Oracle")
class WeightedPLS:
    def __init__(self, weights, d=2):
        self.w=np.asarray(weights,float)
        self.n=len(self.w); self.d=d; self.r=self.n-d
        if self.w.ndim!=1 or not np.all(np.isfinite(self.w)) or np.any(self.w<=0) or not 1<=d<self.n:
            raise ValueError("Require positive finite weights and 1 <= d < n")
        self.p=np.sqrt(self.w)
        self.D=np.diff(np.eye(self.n),n=d,axis=0)
        U,s,vt=np.linalg.svd(self.D/self.p,full_matrices=False)
        self.rho=s*s; self.V=vt.T; self.B=self.V**2
        self.g=(U.T@np.ones(self.r))/s
        self.logrho=np.log(self.rho)
    def weights(self,t):
        return expit(np.asarray(t)[...,None]+self.logrho)
    def inverse(self,s):
        if s==0: return -np.inf
        if s==1: return np.inf
        q=np.log(s)-np.log1p(-s)
        return brentq(lambda t:self.weights(t).mean()-s,q-self.logrho.max()-1,q-self.logrho.min()+1)
    def evaluate(self,t,y,v,vhat,truth,mu=0.):
        t=np.atleast_1d(t)
        f=self.weights(t)
        z=self.V.T@(self.p*y)-mu*self.g
        ez=(f*z)@self.V.T
        e=ez/self.p; a=f@self.B.T
        cvf=f.copy(); cvf[np.isneginf(t)]=self.rho/self.rho.max()
        q=((cvf*z)@self.V.T)/(cvf@self.B.T)/self.p
        rss=np.sum((f*z)**2,axis=1); L=f.sum(axis=1); nu=self.n-L
        scores=np.column_stack((
          np.mean(q*q,axis=1),np.mean(q*q*self.w,axis=1),
          self.n*np.sum((cvf*z)**2,axis=1)/cvf.sum(axis=1)**2,
          np.mean(e*e+v*(1-2*a),axis=1),
          np.mean(e*e*self.w+self.w*v*(1-2*a),axis=1),
          np.mean(e*e+vhat*(1-2*a),axis=1),
          np.full(len(t),np.inf),np.mean((y-e-truth)**2,axis=1)))
        ok=(L>2)&(rss>0)
        scores[ok,6]=np.log(rss[ok]/self.n)+(2*nu[ok]+1)/(L[ok]-2)
        return scores,y-e,a,f.mean(axis=1)
    def select(self,y,v,vhat,truth):
        grid=np.linspace(-20,30,241)-np.log(np.median(self.rho))
        scores,*_=self.evaluate(grid,y,v,vhat,truth)
        result={}
        for k,name in enumerate(NAMES):
            ix=np.flatnonzero((scores[1:-1,k]<scores[:-2,k])&(scores[1:-1,k]<scores[2:,k]))+1
            candidates=[-np.inf,np.inf,float(grid[np.argmin(scores[:,k])])]
            for i in ix:
                res=minimize_scalar(lambda t:self.evaluate(t,y,v,vhat,truth)[0][0,k],
                    bounds=(grid[i-1],grid[i+1]),method="bounded",options={"xatol":1e-9})
                if res.success: candidates.append(float(res.x))
            sc,fit,a,s=self.evaluate(candidates,y,v,vhat,truth)
            j=np.argmin(sc[:,k])
            result[name]=dict(t=candidates[j],S=float(s[j]),objective=float(sc[j,k]),mse=float(sc[j,7]),
                 weighted_mse=float(np.mean((fit[j]-truth)**2*self.w)),fit=fit[j],leverage=1-a[j])
        return result
