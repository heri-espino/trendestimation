"""Five-backend joint-criterion pilot; use --full for matched 100/400 grids."""
import argparse, csv, ctypes as C
from time import perf_counter
import numpy as np
from scipy.linalg import svd, svdvals, eigh, inv, cholesky_banded, cho_solve_banded, cython_lapack
from scipy.optimize import brentq
from scipy.special import expit, logit
from scipy.stats import beta
from threadpoolctl import threadpool_limits
from run import OUT

# Same right-only LAPACK entry point as Experiment005.
cap=cython_lapack.__pyx_capi__['dgesvd']; name=C.pythonapi.PyCapsule_GetName
name.argtypes=[C.py_object]; name.restype=C.c_char_p
ptr=C.pythonapi.PyCapsule_GetPointer; ptr.argtypes=[C.py_object,C.c_char_p];ptr.restype=C.c_void_p
sig=name(cap); assert sig.count(b'int *')==7 and sig.count(b'char *')==2
I=C.POINTER(C.c_int); F=C.POINTER(C.c_double); CH=C.POINTER(C.c_char)
call=C.CFUNCTYPE(None,CH,CH,I,I,F,I,F,F,I,F,I,F,I,I)(ptr(cap,sig))
def right_svd(D):
    A=np.array(D,order='F',dtype=float);m,n=A.shape
    U=np.empty((1,1),order='F');VT=np.empty((m,n),order='F');s=np.empty(m);work=np.empty(1)
    M,N,LDA,LDU,LDVT=map(C.c_int,(m,n,m,1,m)); ju,jv=C.c_char(b'N'),C.c_char(b'S');info=C.c_int();lw=C.c_int(-1)
    def go(w):
        call(C.byref(ju),C.byref(jv),C.byref(M),C.byref(N),A.ctypes.data_as(F),C.byref(LDA),s.ctypes.data_as(F),U.ctypes.data_as(F),C.byref(LDU),VT.ctypes.data_as(F),C.byref(LDVT),w.ctypes.data_as(F),C.byref(lw),C.byref(info))
        if info.value: raise ArithmeticError(f'DGESVD INFO={info.value}')
    go(work);lw.value=max(1,int(work[0]));go(np.empty(lw.value));return s,VT

def selected_inverse(L):
    d,n=L.shape[0]-1,L.shape[1]; z=np.zeros_like(L)
    for i in range(n-1,-1,-1):
        end=min(n,i+d+1); scale=1/L[0,i]
        for j in range(i+1,end):
            z[j-i,i]=-sum(L[k-i,i]*scale*(z[j-k,k] if k<=j else z[k-j,j]) for k in range(i+1,end))
        z[0,i]=scale**2-sum(L[k-i,i]*scale*z[k-i,i] for k in range(i+1,end))
    return z

METHODS=('SVD','Right','Gram','Banded','Naive')
def prepare(y,d,method):
    n=len(y); D=np.diff(np.eye(n),n=d,axis=0); diff=D@y; a=D.mean(axis=0); mu=diff.mean(); h=D.sum(axis=0)
    valid=D==0; delta=mu-(valid.T@diff)/valid.sum(axis=0)
    def scores(e,k,den,removed):
        if np.any(den<=0) or removed<=0: raise ArithmeticError('nonpositive denominator')
        rss=e@e
        return np.array([np.mean(((e+delta*k)/den)**2), n*rss/removed**2, rss/n+.25*(1-2*removed/n)])
    if method in ('SVD','Right','Gram'):
        if method=='SVD':
            U,s,vt=svd(D,full_matrices=False,lapack_driver='gesvd'); rho=s*s; g=U.sum(axis=0)/s; V=vt.T
        elif method=='Right':
            s,vt=right_svd(D);rho=s*s;V=vt.T;g=(V.T@h)/rho
        else:
            rho,V=eigh(D.T@D,subset_by_index=(d,n-1));g=(V.T@h)/rho
        if np.any(rho<=0): raise ArithmeticError('nonpositive spectrum')
        z=V.T@y-mu*g; B=V**2; gamma=(a@V)*g
        def evaluate(lam):
            w=expit(np.log(rho)+np.log(lam));e=V@(w*z);k=V@(w*g)
            return scores(e,k,B@w,(1-gamma)@w),y-e
        return float(mu),evaluate
    Q=D.T@D
    if method=='Banded':
        bands=np.zeros((d+1,n))
        for j in range(d+1): bands[j,:n-j]=np.diag(Q,k=-j)
        def evaluate(lam):
            ab=lam*bands;ab[0]+=1;L=cholesky_banded(ab,lower=True,check_finite=False)
            tau,k=cho_solve_banded((L,True),np.column_stack((y+lam*mu*h,lam*h)),check_finite=False).T
            Z=selected_inverse(L);den=1-Z[0];e=y-tau
            return scores(e,k,den,den.sum()-a@k),tau
    else:
        eye=np.eye(n)
        def evaluate(lam):
            H=inv(eye+lam*Q,check_finite=False);tau=H@(y+lam*mu*h);k=H@(lam*h);den=1-H.diagonal();e=y-tau
            return scores(e,k,den,den.sum()-a@k),tau
    return float(mu),evaluate

def main(full=False):
    rows=[];d=3;ns=(32,64,128,256,512); ms=(100,400) if full else (10,);seeds=(101,102,103) if full else (101,)
    with threadpool_limits(limits=1):
        for n in ns:
            x=np.linspace(0,1,n);f=.6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)
            rho=svdvals(np.diff(np.eye(n),n=d,axis=0))**2;lr=np.log(rho)
            for M in ms:
                targets=np.arange(1,M+1)/(M+1)
                lams=[np.exp(brentq(lambda u:expit(lr+u).mean()-s,logit(s)-lr.max()-2,logit(s)-lr.min()+2)) for s in targets]
                for seed in seeds:
                    y=f+.5*np.random.default_rng(seed).normal(size=n);base=None
                    for method in METHODS:
                        t=perf_counter();r=dict(n=n,M=M,seed=seed,d=d,method=method,mu='',status='failed',score_error='',fit_error='',selected_indices='',elapsed_ms='',message='')
                        try:
                            mu,evaluate=prepare(y,d,method);r['mu']=mu
                            vals=[evaluate(lam) for lam in lams]; scores=np.array([v[0] for v in vals]); fits=np.array([v[1] for v in vals]);idx=np.argmin(scores,axis=0)
                            if not np.all(np.isfinite(scores)) or not np.all(np.isfinite(fits)):raise ArithmeticError('nonfinite result')
                            if method=='SVD':base=(scores,fits,idx)
                            if base is None:raise ArithmeticError('SVD reference failed')
                            bs,bf,bi=base;err=np.max(np.abs(scores-bs)/np.maximum(1,np.abs(bs))); ferr=np.max(np.linalg.norm(fits-bf,axis=1)/np.maximum(1,np.linalg.norm(bf,axis=1)))
                            r.update(status='ok' if err<=2e-6 and ferr<=2e-6 and np.array_equal(idx,bi) else 'parity_failed',score_error=err,fit_error=ferr,selected_indices='/'.join(str(i+1) for i in idx))
                        except (ArithmeticError,ValueError,np.linalg.LinAlgError) as exc:r['message']=str(exc)
                        r['elapsed_ms']=1000*(perf_counter()-t);rows.append(r)
    OUT.mkdir(exist_ok=True)
    with (OUT/('benchmark_full.csv' if full else 'benchmark_pilot.csv')).open('w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('validated',sum(r['status']=='ok' for r in rows),'of',len(rows),'searches')
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--full',action='store_true');main(parser.parse_args().full)
