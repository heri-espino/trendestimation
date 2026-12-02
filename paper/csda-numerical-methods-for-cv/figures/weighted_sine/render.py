"""Same frozen sine observations; fixed illustrative nonuniform weights, no benchmark."""
from pathlib import Path
import json
import csv
import hashlib
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
frozen = np.loadtxt(HERE.parent/"cv_noisy_sine"/"cv_series.csv",
                    delimiter=",", skiprows=1)
x, signal, y = frozen[:,0], frozen[:,1], frozen[:,2]
n,d = len(y),3
assert n == 64
np.testing.assert_allclose(y, np.sin(x)+.4*np.random.default_rng(32).normal(size=n),
                           atol=1e-13, rtol=0)
D = np.diff(np.eye(n), n=d, axis=0)
Q = D.T@D
weights = {"unit":np.ones(n), "weighted":np.where(x<np.pi,1.6,.4)}
np.testing.assert_allclose(np.mean(weights["weighted"]),1.,atol=1e-14)
T = np.linspace(-25,35,6001)
S = np.linspace(0,1,1201)
rows, roots, profiles, fits = [], {}, {}, {}
for name, omega in weights.items():
    p = np.sqrt(omega)
    L = D/p
    _,sigma,Vt = np.linalg.svd(L,full_matrices=False)
    rho,V,z = sigma**2,Vt.T,Vt@(p*y)
    B = V**2
    def calc(t):
        if t == -np.inf:
            w,v,dv = np.zeros_like(rho),rho,np.zeros_like(rho)
        elif t == np.inf:
            w = v = np.ones_like(rho)
            dv = np.zeros_like(rho)
        else:
            w = v = 1/(1+np.exp(-t)/rho)
            dv = v*(1-v)
        e,a = V@(v*z),B@v
        q = e/a
        dq = (V@(dv*z)-q*(B@dv))/a
        rss = np.sum((v*z)**2)
        cv = np.mean(q*q)
        gcv = n*rss/v.sum()**2
        dc = 2*np.mean(q*dq)
        dg = 2*n*(np.sum(v*dv*z*z)-rss*dv.sum()/v.sum())/v.sum()**2
        tau = y-(V@(w*z))/p
        return w.mean(),cv,gcv,dc,dg,np.mean(q*q/omega),np.mean((tau-signal)**2),tau,q
    def verify(t):
        a=calc(t)
        if not np.isfinite(t):
            return None
        lam=np.exp(t)
        direct=np.linalg.solve(np.diag(omega)+lam*Q,omega*y)
        np.testing.assert_allclose(a[7],direct,atol=2e-9,rtol=1e-8)
        q=[]
        for i in range(n):
            om=omega.copy()
            om[i]=0.
            td=np.linalg.solve(np.diag(om)+lam*Q,om*y)
            q.append(p[i]*(y[i]-td[i]))
        np.testing.assert_allclose(q,a[8],atol=2e-8,rtol=1e-8)
        return float(np.max(np.abs(np.array(q)-a[8])))
    A=np.array([calc(t)[:7] for t in T])
    roots[name]={}
    for criterion,col,grad in [("CV",1,3),("GCV",2,4)]:
        indices=np.flatnonzero(A[:-1,grad]*A[1:,grad]<0)
        minima=[]
        points=[]
        for i in indices:
            t=brentq(lambda t:calc(t)[grad],T[i],T[i+1],xtol=1e-13)
            kind="minimum" if A[i,grad]<0 else "maximum"
            a=calc(t)
            points.append(dict(kind=kind,log_lambda=float(t),S=float(a[0]),
                               penalty=float(np.exp(t)),score_rmse=float(np.sqrt(a[col])),
                               bracket=[float(T[i]),float(T[i+1])]))
            if kind=="minimum":
                minima.append(t)
        roots[name][criterion]=points
        best=min([-np.inf,*minima,np.inf],key=lambda t:calc(t)[col])
        chosen=[(criterion,best,"selected_limit" if not np.isfinite(best) else "selected")]
        if name=="weighted" and criterion=="GCV":
            assert best==-np.inf and len(minima)==1
            chosen.append(("GCV (local)",minima[0],"interior_local_minimum"))
        for label,t,status in chosen:
            a=calc(t)
            row=dict(weights=name,criterion=label,status=status,S=float(a[0]),
                penalty=float(np.exp(t)) if t!=np.inf else None,
                native_rmse=float(np.sqrt(a[col])),raw_cv_rmse=float(np.sqrt(a[5])),
                trend_rmse=float(np.sqrt(a[6])),max_deletion_error=verify(t))
            rows.append(row)
            fits[(name,label)]=a[7]
    profile=[]
    for s in S:
        if s==0: t=-np.inf
        elif s==1: t=np.inf
        else:
            odds=s/(1-s)
            t=brentq(lambda t:calc(t)[0]-s,np.log(odds/rho.max()),np.log(odds/rho.min()))
        a=calc(t)
        profile.append([s,np.sqrt(a[1]),np.sqrt(a[2]),np.sqrt(a[5])])
    profiles[name]=np.array(profile)

assert [sum(p["kind"]=="minimum" for p in roots[k]["CV"]) for k in weights]==[2,1]
expected=np.array([[.960227712,25852.961733,.424042045,.424042045,.0684984],
 [.963050508,33817.319669,.428787148,.424086226,.0694639],
 [.965039601,34258.581889,.420349247,.428963021,.12589771],
 [0,0,.360379879,.474319229,.397567466],
 [.964663210,32981.705292,.420841261,.428880214,.12530539]])
# Check recorded selections, independently of manuscript rounding.
actual=np.array([[r[k] for k in ("S","penalty","native_rmse","raw_cv_rmse","trend_rmse")] for r in rows])
# Final local GCV row is verified against direct deletion; its expected
# values are derived from the stationary root and may differ by rounding.
np.testing.assert_allclose(actual[:4],expected[:4],rtol=2e-6,atol=2e-7)
np.testing.assert_allclose(actual[4,:3],expected[4,:3],rtol=2e-6,atol=2e-7)
with (HERE/"results.csv").open("w",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
for name,profile in profiles.items():
    np.savetxt(HERE/f"profile_{name}.csv",profile,delimiter=",",
               header="smoothness,cv_rmse,gcv_rmse,raw_cv_rmse",comments="")
np.savetxt(HERE/"selected_fits.csv",np.column_stack([x,signal,y,weights["weighted"],*fits.values()]),
    delimiter=",",header="x,signal,y,omega,unit_CV,unit_GCV,weighted_CV,weighted_GCV,weighted_GCV_local",comments="")
lines=[r"\begin{tabular}{@{}llrrrrr@{}}",r"\toprule",
       r"Weights & Selector & $s$ & $\lambda$ & Native RMSE & Raw CV RMSE & Trend RMSE\\",r"\midrule"]
for r in rows:
    label="Unit" if r["weights"]=="unit" else "Nonuniform"
    criterion=r["criterion"] if r["status"]!="selected_limit" else "GCV (limit)"
    lam="$0^+$" if r["status"]=="selected_limit" else f'{r["penalty"]:.2f}'
    lines.append(f'{label} & {criterion} & {r["S"]:.6f} & {lam} & {r["native_rmse"]:.6f} & {r["raw_cv_rmse"]:.6f} & {r["trend_rmse"]:.6f}'+r"\\")
lines += [r"\bottomrule",r"\end{tabular}"]
(HERE/"table.tex").write_text("\n".join(lines)+"\n",encoding="ascii")

plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,"axes.labelsize":8,
    "xtick.labelsize":7,"ytick.labelsize":7,"legend.fontsize":7,
    "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,
    "ps.fonttype":42,"figure.facecolor":"white"})
fig,(ax,bx)=plt.subplots(1,2,figsize=(7.15,3.35),layout="constrained")
blue,orange,ink="#0072B2","#D55E00","#202B38"
ax.axvspan(x[0],np.pi,color=blue,alpha=.07)
ax.axvspan(np.pi,x[-1],color=orange,alpha=.07)
ax.scatter(x,y,color="#A3A9B3",s=12,label="Observations",zorder=3)
ax.plot(x,signal,color=ink,ls="--",lw=1.3,label="True signal")
ax.plot(x,fits[("unit","CV")],color=blue,lw=1.5,label="Unit CV")
ax.plot(x,fits[("weighted","CV")],color=orange,lw=1.6,label="Weighted CV")
for pos,weight in [(np.pi/2,1.6),(3*np.pi/2,.4)]:
    ax.text(pos,.96,rf"$\omega={weight}$",transform=ax.get_xaxis_transform(),ha="center",va="top")
ax.set(xlabel="$x$",ylabel="Value",title="(a) Fidelity weights and fitted trends",ylim=(min(-1.9,y.min()-.15),max(1.9,y.max()+.15)))
ax.legend(frameon=False,ncol=2,loc="lower left")
P=profiles["weighted"]
bx.plot(P[:,0],P[:,1],color=blue,lw=1.5,label="Weighted CV")
bx.plot(P[:,0],P[:,2],color=orange,lw=1.5,label="Weighted GCV")
for r in rows[2:]:
    co=blue if r["criterion"]=="CV" else orange
    bx.scatter(r["S"],r["native_rmse"],color=co,s=28,zorder=5,
               marker="o" if r["status"]!="interior_local_minimum" else "x")
bx.annotate("GCV limit",(0,rows[3]["native_rmse"]),xytext=(12,10),textcoords="offset points",fontsize=7)
bx.annotate("CV / GCV\ninterior minima",(rows[2]["S"],rows[2]["native_rmse"]),
            xytext=(-12,16),textcoords="offset points",ha="right",fontsize=7)
bx.set(xlabel="Normalized smoothness $s$",ylabel="Native CV / GCV RMSE",
       title="(b) Weighted selection criteria",xlim=(-.015,1.015),ylim=(.34,.56))
bx.legend(frameon=False,loc="upper center")
for a in (ax,bx): a.grid(alpha=.15,lw=.5)
for ext in ("pdf","png","svg"): fig.savefig(HERE/f"weighted_sine.{ext}",dpi=220)
plt.close(fig)
meta=dict(n=n,d=d,mu=0,seed=32,noise_sd=.4,weight_definition="first half 1.6; second half 0.4",
          scan=[-25,35,6001],stationary_points=roots,selected=rows,
          caveat="Same homoscedastic realization; weights illustrative, not known precisions. Finite scan, no global certificate.",
          source_sha256=hashlib.sha256((HERE.parent/"cv_noisy_sine"/"cv_series.csv").read_bytes()).hexdigest())
(HERE/"verification.json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf-8")
print(json.dumps(meta,indent=2))
