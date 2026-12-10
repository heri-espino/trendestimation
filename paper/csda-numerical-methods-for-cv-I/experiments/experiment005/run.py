"""Beta-mixture illustrations and matched numerical benchmark."""
from __future__ import annotations
import csv, ctypes as C, hashlib, json, math, platform, subprocess, sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter
import numpy as np
import scipy
from scipy.linalg import eigh, cho_solve_banded, cython_lapack
from scipy.optimize import brentq, minimize_scalar
from scipy.special import expit
from scipy.stats import beta
from threadpoolctl import threadpool_limits, threadpool_info
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
OUT=HERE/"outputs"
sys.path.insert(0,str(ROOT/"paper/benchmarks/experiment006"))
from selected_inverse import BandedTrace
from trendestimation.core import difference_matrix
METHODS=("SVD","Right","Gram","Banded")
NS=(64,128,256,512,1024,2048)
SEEDS=(101,102,103)
COLORS=("#0072B2","#009E73","#CC79A7","#D55E00")
TOL=2e-6

def signal(x):
    return .6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)

def data(n,seed):
    x=np.linspace(0,1,n); f=signal(x)
    return x,f,f+.5*np.random.default_rng(seed).normal(size=n)

def grid(n,d,m=40):
    return np.exp(np.linspace(-12,min(np.log(1e10),2*d*np.log(n/(4*np.pi))),m))

# SciPy's public Cython LAPACK declarations expose the Fortran wrapper
# without hidden string lengths. Validate capsule ABI before using it.
capsule=cython_lapack.__pyx_capi__["dgesvd"]
getname=C.pythonapi.PyCapsule_GetName
getname.argtypes=[C.py_object]; getname.restype=C.c_char_p
getptr=C.pythonapi.PyCapsule_GetPointer
getptr.argtypes=[C.py_object,C.c_char_p]; getptr.restype=C.c_void_p
name=getname(capsule)
assert name.count(b"int *")==7 and name.count(b"char *")==2, name
I=C.POINTER(C.c_int); F=C.POINTER(C.c_double); CH=C.POINTER(C.c_char)
gesvd=C.CFUNCTYPE(None,CH,CH,I,I,F,I,F,F,I,F,I,F,I,I)(getptr(capsule,name))
def dgesvd(D,right=False):
    A=np.array(D,dtype=np.float64,order="F",copy=True); m,n=A.shape; r=min(m,n)
    U=np.empty((1,1) if right else (m,r),order="F")
    VT=np.empty((r,n),order="F"); s=np.empty(r); work=np.empty(1)
    M,N,LDA,LDU,LDVT=map(C.c_int,(m,n,max(1,m),1 if right else m,r))
    jobu=C.c_char(b"N" if right else b"S"); jobvt=C.c_char(b"S")
    info=C.c_int(); lw=C.c_int(-1)
    def call(w):
        gesvd(C.byref(jobu),C.byref(jobvt),C.byref(M),C.byref(N),
              A.ctypes.data_as(F),C.byref(LDA),s.ctypes.data_as(F),
              U.ctypes.data_as(F),C.byref(LDU),VT.ctypes.data_as(F),
              C.byref(LDVT),w.ctypes.data_as(F),C.byref(lw),C.byref(info))
        if info.value: raise ArithmeticError(f"DGESVD INFO={info.value}")
    call(work); lw.value=max(1,int(work[0])); call(np.empty(lw.value))
    return s,VT

def prepare(n,d,y,m):
    if m=="Banded": return BandedTrace(n,d)
    D=difference_matrix(n,d)
    if m=="Gram":
        rho,V=eigh(D.T@D,subset_by_index=[d,n-1],check_finite=False)
        if np.any(rho<=0): raise ArithmeticError("Nonpositive retained Gram eigenvalue")
    else:
        s,vt=dgesvd(D,m=="Right"); rho=s*s; V=vt.T
    V=np.ascontiguousarray(V)
    return rho,V,V**2,V.T@y

def score(p,y,lam,c,m):
    if m=="Banded":return p.fit_stats(y,lam,0.,c)["score"]
    rho,V,B,z=p; w=lam*rho/(1+lam*rho); wz=w*z
    if c=="cv":return float(np.mean(((V@wz)/(B@w))**2))
    return float(len(y)*(wz@wz)/w.sum()**2)

def fit(p,y,lam,m):
    if m=="Banded":return cho_solve_banded((p.factor(lam),True),y,check_finite=False)
    rho,V,_,z=p;return y-V@((lam*rho/(1+lam*rho))*z)

def batch(p,y,ts,c):
    rho,V,B,z=p; w=expit(np.log(rho)[:,None]+ts); e=V@(w*z[:,None])
    scores=np.mean((e/(B@w))**2,axis=0) if c=="cv" else len(y)*np.sum((w*z[:,None])**2,axis=0)/w.sum(axis=0)**2
    return scores,e,w

def exact_checks():
    x,f,y=data(12,99);D=difference_matrix(12,2);Q=D.T@D
    s,vt=dgesvd(D,True); sr=np.linalg.svd(D,compute_uv=False)
    np.testing.assert_allclose(s,sr,rtol=1e-12)
    np.testing.assert_allclose((vt.T*s**2)@vt,Q,atol=1e-11)
    for lam in (.02,1.,100.):
        H=np.linalg.solve(np.eye(12)+lam*Q,np.eye(12))
        cv=[]
        for i in range(12):
            mask=np.ones(12); mask[i]=0
            cv.append(y[i]-np.linalg.solve(np.diag(mask)+lam*Q,mask*y)[i])
        exact={"cv":np.mean(np.square(cv)),"gcv":np.mean((y-H@y)**2)/(1-np.trace(H)/12)**2}
        for m in METHODS:
            p=prepare(12,2,y,m)
            for c in exact:np.testing.assert_allclose(score(p,y,lam,c,m),exact[c],rtol=1e-7,atol=1e-9)
            np.testing.assert_allclose(fit(p,y,lam,m),H@y,rtol=1e-7,atol=1e-9)

def write_csv(name,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def text(name,s): (OUT/name).write_text(s+"\n",encoding="utf-8")
def save(fig,name):
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=220)
    plt.close(fig)
def style():
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
def pilot():
    rows=[]
    for d in range(1,7):
        for n in (64,128,256):
            for seed in (201,202,203):
                _,f,y=data(n,seed);p=prepare(n,d,y,"SVD")
                ts=np.linspace(-12,min(32,2*d*np.log(n/(4*np.pi))),200)
                vals,e,w=batch(p,y,ts,"cv");i=int(np.argmin(vals))
                rows.append(dict(d=d,n=n,seed=seed,lambda_=float(np.exp(ts[i])),cv=float(vals[i]),mse=float(np.mean((y-e[:,i]-f)**2))))
    write_csv("pilot.csv",rows)
    agg={d:np.sqrt(np.mean([r["mse"] for r in rows if r["d"]==d])) for d in range(1,7)}
    d=min(agg,key=agg.get);text("pilot.json",json.dumps(dict(selected_d=d,rmse=agg),indent=2))
    return d,agg

def illustration():
    x,f,y=data(64,32);d=3;p=prepare(64,d,y,"SVD");rho,V,B,z=p
    def calc(t):
        w=expit(np.log(rho)+t); dw=w*(1-w)
        e=V@(w*z);a=B@w;de=V@(dw*z);da=B@dw;q=e/a
        return w.mean(),float(np.mean(q*q)),float(2*np.mean(q*(de-q*da)/a))
    ts=np.linspace(-15,35,6001); w=expit(np.log(rho)[:,None]+ts);dw=w*(1-w)
    E=V@(w*z[:,None]);A=B@w;Q=E/A
    G=2*np.mean(Q*(V@(dw*z[:,None])-Q*(B@dw))/A,axis=0)
    roots=[]
    for i in np.where(G[:-1]*G[1:]<0)[0]:
        t=brentq(lambda t:calc(t)[2],ts[i],ts[i+1]);s,c,_=calc(t)
        if not .001<s<.99999:continue
        kind="min" if G[i]<0 else "max"
        roots.append(dict(type=kind,log_lambda=float(t),lambda_=float(np.exp(t)),smoothness=float(s),cv_rmse=float(np.sqrt(c))))
    mins=[r for r in roots if r["type"]=="min"];assert len(mins)>=2,roots
    DD=difference_matrix(64,d);qq=DD.T@DD
    for r in mins:
        lam=r["lambda_"]; residuals=[]
        for i in range(64):
            mask=np.ones(64);mask[i]=0
            residuals.append(y[i]-np.linalg.solve(np.diag(mask)+lam*qq,mask*y)[i])
        direct=np.sqrt(np.mean(np.square(residuals)))
        np.testing.assert_allclose(direct,r["cv_rmse"],atol=1e-8,rtol=1e-8)
        r["direct_rmse"]=float(direct)
    write_csv("stationary.csv",[dict(r,direct_rmse=r.get("direct_rmse","")) for r in roots])
    write_csv("illustration_series.csv",[dict(x=a,signal=b,observation=c) for a,b,c in zip(x,f,y)])
    fig,(a,b)=plt.subplots(1,2,figsize=(7.15,3.25),layout="constrained")
    a.scatter(x,y,s=12,color="#999999",label="Observations");a.plot(x,f,"k--",label="Signal")
    for j,r in enumerate(mins):a.plot(x,fit(p,y,r["lambda_"],"SVD"),color=COLORS[j%4],label=f"Minimum {j+1}")
    a.set(xlabel="$x$",ylabel="Value",title="(a) Competing trend fits");a.legend(frameon=False,fontsize=7)
    b.plot(w.mean(axis=0),np.sqrt(np.mean(Q*Q,axis=0)),color="#222222")
    for r in roots:b.scatter(r["smoothness"],r["cv_rmse"],s=22,color=COLORS[0] if r["type"]=="min" else "#777777")
    b.set(xlabel="Normalized smoothness",ylabel="CV RMSE",title="(b) Detected stationary points")
    save(fig,"beta_illustration")
    text("illustration_findings.tex","The scan detects "+str(len(mins))+" local minima, with "+", ".join(f"$s={r['smoothness']:.4f}$ (RMSE {r['cv_rmse']:.4f})" for r in mins)+". Direct deletion agrees at the minima.")

def forecast():
    x=np.linspace(0,1,71);f=signal(x);y=f+.5*np.random.default_rng(32).normal(size=71);train=y[:64]
    rows=[]; paths={}
    for d in range(1,7):
        p=prepare(64,d,train,"SVD");rho,V,B,z=p
        ts=np.linspace(-25,35,6001)
        for c in ("cv","gcv"):
            scores,e,w=batch(p,train,ts,c)
            def val(t):return score(p,train,np.exp(t),c,"SVD")
            candidates=[(scores[0],train-e[:,0],float(w[:,0].mean())),(scores[-1],train-e[:,-1],float(w[:,-1].mean()))]
            for i in np.where((scores[1:-1]<scores[:-2])&(scores[1:-1]<scores[2:]))[0]+1:
                r=minimize_scalar(val,bounds=(ts[i-1],ts[i+1]),method="bounded")
                candidates.append((r.fun,fit(p,train,np.exp(r.x),"SVD"),float(expit(np.log(rho)+r.x).mean())))
            for weights,s in [(rho/rho.max(),0.),(np.ones_like(rho),1.)]:
                wz=weights*z; resid=V@wz
                v=np.mean((resid/(B@weights))**2) if c=="cv" else 64*(wz@wz)/weights.sum()**2
                candidates.append((v,train if s==0 else train-resid,s))
            obj,h,s=min(candidates,key=lambda t:t[0])
            degree=d-1; u=np.arange(-7,1)/7; up=np.arange(1,8)/7
            if degree:
                co=np.linalg.lstsq(np.column_stack([u**j for j in range(1,degree+1)]),h[-8:]-h[-1],rcond=None)[0]
                pred=h[-1]+np.column_stack([up**j for j in range(1,degree+1)])@co
            else:pred=np.repeat(h[-1],7)
            rows.append(dict(d=d,criterion=c,score=float(obj),smoothness=s,trend_rmse=float(np.sqrt(np.mean((h-f[:64])**2))),future_rmse=float(np.sqrt(np.mean((pred-f[64:])**2)))))
            paths[d,c]=np.r_[h,pred]
    write_csv("forecast.csv",rows)
    write_csv("forecast_series.csv",[dict(x=x[i],signal=f[i],observation=y[i],**{f"d{d}_{c}":paths[d,c][i] for d in range(1,7) for c in ("cv","gcv")}) for i in range(71)])
    fig,(a,b)=plt.subplots(1,2,figsize=(7.15,3.25),layout="constrained")
    a.axvspan(x[63],1,color="#dddddd",alpha=.5);a.scatter(x[:64],train,s=9,color="#999999");a.scatter(x[64:],y[64:],s=10,facecolors="none",edgecolors="#777777");a.plot(x,f,"k--",label="Signal")
    for d in range(1,7):a.plot(x,paths[d,"cv"],label=f"$d={d}$",lw=1)
    a.set(xlabel="$x$",ylabel="Value",title="(a) CV-selected fits");a.legend(ncol=2,fontsize=7,frameon=False)
    for c,col in zip(("cv","gcv"),COLORS):
        z=[r for r in rows if r["criterion"]==c]
        for k,ls in [("trend_rmse","-"),("future_rmse","--")]:b.plot(range(1,7),[r[k] for r in z],marker="o",color=col,ls=ls,label=c.upper()+" "+k.split("_")[0])
    b.set(xlabel="Difference order $d$",ylabel="Signal RMSE",xticks=range(1,7),title="(b) Historical and future errors");b.legend(fontsize=7,frameon=False)
    save(fig,"beta_forecast")
    findings=[]
    for c in ("cv","gcv"):
        z=[r for r in rows if r["criterion"]==c];best=min(z,key=lambda r:r["score"]);future=min(z,key=lambda r:r["future_rmse"])
        findings.append(f"{c.upper()} selects $d={best['d']}$ (future RMSE {best['future_rmse']:.4f}); the smallest observed future RMSE is {future['future_rmse']:.4f} at $d={future['d']}$.")
    text("forecast_findings.tex"," ".join(findings)+" These are single-realization diagnostics, not a general forecast-risk ranking.")

def timing(d):
    rows=[];profiles=[]
    for n in NS:
        lam=grid(n,d)
        for seed in SEEDS:
            _,f,y=data(n,seed)
            for c in ("cv","gcv"):
                results={};shift=(seed+(c=="gcv"))%4
                for m in METHODS[shift:]+METHODS[:shift]:
                    try:
                        t0=perf_counter();p=prepare(n,d,y,m);t1=perf_counter()
                        first=score(p,y,lam[0],c,m);t2=perf_counter()
                        vals=np.r_[first,[score(p,y,l,c,m) for l in lam[1:]]];t3=perf_counter()
                        if not np.all(np.isfinite(vals)):raise ArithmeticError("Nonfinite score")
                        best=int(np.argmin(vals));h=fit(p,y,lam[best],m);t4=perf_counter()
                        results[m]=(np.array([t1-t0,t2-t0,t3-t2,t4-t3,t4-t0])*1000,vals,best,h)
                        del p
                    except Exception as exc:results[m]=str(exc)
                ref=results["SVD"]
                for m in METHODS:
                    r=dict(n=n,d=d,seed=seed,criterion=c,method=m,status="failed",setup_ms="",first_ms="",remaining_ms="",fit_ms="",total_ms="",best_index="",best_lambda="",best_score="",boundary="",max_score_error="",fit_error="",error="")
                    it=results[m]
                    if isinstance(it,str):r["error"]=it
                    else:
                        times,vals,i,h=it
                        r.update(dict(zip(("setup_ms","first_ms","remaining_ms","fit_ms","total_ms"),map(float,times))))
                        r.update(best_index=i,best_lambda=float(lam[i]),best_score=float(vals[i]),boundary=int(i in (0,len(lam)-1)))
                        if not isinstance(ref,str):
                            err=float(np.max(np.abs(vals-ref[1])/np.maximum(1.,np.abs(ref[1]))));ferr=float(np.linalg.norm(h-ref[3])/max(1.,np.linalg.norm(ref[3])))
                            r.update(max_score_error=err,fit_error=ferr,status="ok" if err<=TOL and ferr<=TOL and i==ref[2] else "parity_failed")
                        for j,l in enumerate(lam):profiles.append(dict(n=n,d=d,seed=seed,criterion=c,method=m,index=j,lambda_=float(l),score=float(vals[j])))
                    rows.append(r)
        print(f"Completed n={n}",flush=True)
        write_csv("raw_timings.csv",rows);write_csv("candidate_scores.csv",profiles)
    return rows

def summarize(rows,d,agg):
    def values(n,c,m,k):
        return [r[k] for r in rows if (r["n"],r["criterion"],r["method"],r["status"])==(n,c,m,"ok")]
    lines=[r"\begin{table*}[t]",r"\centering\small",r"\caption{Median complete-search time in ms (first-score latency in parentheses); each cell has three matched realizations unless marked otherwise. A dash denotes no valid timings.}",r"\label{tab:matched-timing}",r"\begin{tabular}{@{}rrllll@{}}",r"\toprule",r"$n$ & Criterion & SVD & Right-only & Gram & Banded\\",r"\midrule"]
    for n in NS:
        for c in ("cv","gcv"):
            cells=[str(n),c.upper()]
            for m in METHODS:
                v=values(n,c,m,"total_ms");u=values(n,c,m,"first_ms")
                cells.append((f"{np.median(v):.2f} ({np.median(u):.2f})" if v else "--")+(f" [{len(v)}/3]" if len(v)<3 else ""))
            lines.append(" & ".join(cells)+r"\\")
    text("benchmark_table.tex","\n".join(lines+[r"\bottomrule",r"\end{tabular}",r"\end{table*}"]))
    valid=[r for r in rows if r["status"]=="ok"];boundary=sum(r["boundary"] for r in valid)
    text("benchmark_findings.tex",f"The pilot selects $d={d}$ (pooled signal RMSE {agg[d]:.4f}). {len(valid)} of {len(rows)} searches pass numerical parity checks; {boundary} valid searches select a grid boundary. The timing table uses valid runs only, with counts shown when incomplete. Raw failures and all computed profiles are retained.")
    fig,axes=plt.subplots(2,2,figsize=(7.15,5.2),layout="constrained")
    for ax,(c,k) in zip(axes.flat,[(c,k) for c in ("cv","gcv") for k in ("first_ms","total_ms")]):
        for m,col in zip(METHODS,COLORS):
            vals=[values(n,c,m,k) for n in NS];med=[np.median(v) if len(v)==3 else np.nan for v in vals]
            ax.plot(NS,med,marker="o",label=m,color=col)
        ax.set(xscale="log",yscale="log",xticks=NS,xticklabels=[str(n) for n in NS],xlabel="$n$",ylabel="Time (ms)",title=c.upper()+(" first score" if k=="first_ms" else " complete search"));ax.grid(alpha=.18)
    axes[0,0].legend(fontsize=7,frameon=False)
    save(fig,"timing")
    # Retain distributions as requested in prior revision: independent per n.
    fig,axes=plt.subplots(2,3,figsize=(7.15,5.1),layout="constrained")
    for n,ax in zip(NS,axes.flat):
        for j,m in enumerate(METHODS):
            for k,c in enumerate(("cv","gcv")):
                v=np.array(values(n,c,m,"total_ms"))
                if not len(v):continue
                x=j+(-.18 if k==0 else .18);z=np.log10(v);col=COLORS[0 if k==0 else 3]
                if len(v)>1 and np.ptp(z)>1e-12:
                    violin=ax.violinplot(z,positions=[x],widths=.30,showextrema=False)
                    for body in violin["bodies"]:body.set_facecolor(col);body.set_alpha(.25)
                q=np.quantile(v,[.25,.5,.75])
                ax.bxp([dict(q1=np.log10(q[0]),med=np.log10(q[1]),q3=np.log10(q[2]),whislo=z.min(),whishi=z.max(),fliers=[])],positions=[x],widths=.11,showfliers=False,manage_ticks=False)
                ax.scatter(x+np.linspace(-.04,.04,len(z)),z,s=9,color=col)
        ax.set(title=f"$n={n}$",xticks=range(4),xticklabels=["SVD","Right","Gram","Band"],ylabel="Time (ms, log scale)")
        from matplotlib.ticker import FuncFormatter
        ax.yaxis.set_major_formatter(FuncFormatter(lambda t,_:f"{10**t:.3g}"))
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=COLORS[0],label="CV"),Patch(color=COLORS[3],label="GCV")],loc="outside upper center",ncol=2,frameon=False)
    save(fig,"timing_violin_boxplot")

def main():
    OUT.mkdir(exist_ok=True);style()
    with threadpool_limits(limits=1):
        exact_checks()
        for m in METHODS:
            p=prepare(16,2,np.arange(16.),m)
            for c in ("cv","gcv"):score(p,np.arange(16.),1.,c,m)
        d,agg=pilot();print("Selected d",d,agg,flush=True)
        illustration();forecast();rows=timing(d);summarize(rows,d,agg)
        pools=threadpool_info()
    manifest=dict(source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),selected_d=d,python=sys.version,platform=platform.platform(),numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,attempted=len(rows),valid=sum(r["status"]=="ok" for r in rows),hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in OUT.iterdir() if f.is_file() and f.name!="manifest.json"})
    text("manifest.json",json.dumps(manifest,indent=2));print(manifest["valid"],"of",len(rows),"valid",flush=True)
if __name__=="__main__":main()
