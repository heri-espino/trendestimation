"""Experiment001 identity checks and illustration; Experiment002 paired simulation."""
from pathlib import Path
import csv,json,hashlib,os
import numpy as np
import scipy
from weighted import WeightedPLS,NAMES
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import awesomefigures as af
HERE=Path(__file__).resolve().parent
A=HERE/"experiment001"/"outputs"; B=HERE/"experiment002"/"outputs"
for p in (A,B): p.mkdir(parents=True,exist_ok=True)
def csvout(p,rows):
    with p.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def save(fig,p):
    for ext in ("pdf","svg","png"):
        af.save_figure(fig,p.with_suffix("."+ext),dpi=240 if ext=="png" else 160)
        assert p.with_suffix("."+ext).stat().st_size>500
    plt.close(fig)
def norm(w): return w/w.mean()
af.set_style("elegante",palette="okabe-ito",font="STIXGeneral",use_tex=False,rasterize=False)
font=font_manager.findfont("STIXGeneral",fallback_to_default=False)
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
    "axes.labelsize":9,"axes.titlesize":10,"legend.fontsize":7.5,"pdf.fonttype":42,"svg.fonttype":"none"})
colors=af.color_palette("okabe-ito",as_hex=True)
rng=np.random.default_rng(862); n=12; y=rng.normal(size=n); theta=np.sin(np.arange(n)/3)
v=np.linspace(.02,.3,n); w=norm(1/v); errors=[]
for d in (1,2,3,4):
    obj=WeightedPLS(w,d); D=obj.D; W=np.diag(w); Q=D.T@D
    for mu in (0.,.13):
        for lam in (.03,1.,40.):
            sc,fit,a,s=obj.evaluate(np.log(lam),y,v,v,theta,mu)
            A0=W+lam*Q; rhs=w*y+lam*mu*D.T@np.ones(n-d)
            direct=np.linalg.solve(A0,rhs); H=np.linalg.solve(A0,W)
            np.testing.assert_allclose(fit[0],direct,atol=1e-9,rtol=1e-9)
            np.testing.assert_allclose(a[0],1-np.diag(H),atol=1e-10)
            loo=[]
            for i in range(n):
                wd=w.copy();wd[i]=0
                deleted=np.linalg.solve(np.diag(wd)+lam*Q,wd*y+lam*mu*D.T@np.ones(n-d))
                loo.append(y[i]-deleted[i])
            np.testing.assert_allclose(sc[0,:2],[np.mean(np.square(loo)),np.mean(w*np.square(loo))],atol=1e-9)
            scaled=WeightedPLS(7*w,d).evaluate(np.log(7*lam),y,v,v,theta,mu)
            np.testing.assert_allclose(scaled[1],fit,atol=1e-9);np.testing.assert_allclose(scaled[3],s,atol=1e-10)
            np.testing.assert_allclose(obj.weights(obj.inverse(s[0])).mean(),s[0],atol=1e-11)
            affine=direct-H@y; bias=H@theta+affine-theta; C=np.diag(v)
            for M in (np.eye(n),W):
                R=(bias@M@bias+np.trace(M@H@C@H.T))/n
                expected=(bias@M@bias+np.trace(M@(np.eye(n)-H)@C@(np.eye(n)-H).T)+2*np.trace(M@H@C)-np.trace(M@C))/n
                np.testing.assert_allclose(expected,R,atol=1e-10)
            e=y-direct
            np.testing.assert_allclose(sc[0,3:5],[np.mean(e*e+v*(2*np.diag(H)-1)),np.mean(w*(e*e+v*(2*np.diag(H)-1)))],atol=1e-10)
            errors.append(dict(d=d,mu=mu,penalty=lam,fit_max_error=float(np.max(abs(fit[0]-direct))),cv_raw=float(sc[0,0]),smoothness=float(s[0])))
csvout(A/"identity_checks.csv",errors)
print("Verified",len(errors),"direct-system cases and",len(errors)*n,"deleted refits",flush=True)
N=80; x=np.linspace(0,1,N)
signals={"Sine":np.sin(2*np.pi*x),"Peak":np.sin(2*np.pi*x)+.6*np.exp(-((x-.72)/.075)**2)}
variances={"Constant":np.full(N,.22**2),"Heterogeneous":np.where(x<.5,.1**2,.5**2)}
POLICIES=("Unit","Known","Calibrated","Reversed")
rows=[]; raw=[]; example=None
for si,(signal,truth) in enumerate(signals.items()):
    for vi,(noise,v) in enumerate(variances.items()):
        for seed in range(100):
            rng=np.random.default_rng(np.random.SeedSequence([20261209,si,vi,seed]))
            y=truth+np.sqrt(v)*rng.normal(size=N)
            cal=truth+np.sqrt(v)*rng.normal(size=(12,N))
            sample=cal.var(axis=0,ddof=1); vhat=.85*sample+.15*sample.mean()
            weights=dict(Unit=np.ones(N),Known=norm(1/v),Calibrated=norm(1/vhat),Reversed=norm(1/v[::-1]))
            if (si,vi,seed)==(1,1,0): example=(truth,v,y,vhat,weights,{})
            for policy in POLICIES:
                obj=WeightedPLS(weights[policy]); sel=obj.select(y,v,vhat,truth)
                for name,rec in sel.items():
                    rows.append(dict(signal=signal,noise=noise,seed=seed,weight=policy,criterion=name,
                             log_lambda=rec["t"],smoothness=rec["S"],objective=rec["objective"],
                             mse=rec["mse"],weighted_mse=rec["weighted_mse"]))
                if (si,vi,seed)==(1,1,0): example[-1][policy]=(obj,sel)
            for i in range(N):
                raw.append(dict(signal=signal,noise=noise,seed=seed,i=i,x=x[i],truth=truth[i],y=y[i],
                                variance=v[i],calibration_variance=sample[i],shrunk_variance=vhat[i]))
        print(signal,noise,"100 paired replicates complete",flush=True)
assert len(rows)==4*100*4*len(NAMES)
csvout(B/"selections.csv",rows);csvout(B/"realizations.csv",raw)
truth,v,y,vhat,weights,fits=example
fig,axes=plt.subplots(2,2,figsize=(7.15,5.25),layout="constrained")
a,b,c,e=axes.flat
a.plot(x,weights["Known"],label="Known precision",c=colors[4],marker="")
a.plot(x,weights["Calibrated"],label="Calibrated precision",c=colors[2],marker="")
a.axhline(1,ls=":",c="#777777");a.set(title="(a) Normalized fidelity weights",xlabel="$x$",ylabel="Weight");a.legend(frameon=False)
b.scatter(x,y,s=9,c="#999999",alpha=.5,label="Observations")
b.plot(x,truth,c="#222222",lw=1.7,label="Signal",marker="")
profile=[]
for j,policy in enumerate(POLICIES):
    obj,sel=fits[policy]; rec=sel["CV_raw"]; co=colors[(4,2,5,6)[j]]
    b.plot(x,rec["fit"],c=co,lw=1.2,label=policy,marker="")
    c.plot(x,rec["leverage"],c=co,label=policy,marker="")
    ss=np.linspace(.005,.995,201);tt=[obj.inverse(s) for s in ss]
    sc,*_=obj.evaluate(tt,y,v,vhat,truth)
    e.plot(ss,sc[:,0],c=co,label=policy,marker="")
    e.scatter(rec["S"],rec["objective"],c=co,s=18)
    profile.extend(dict(weight=policy,S=s,**dict(zip(NAMES,row))) for s,row in zip(ss,sc))
b.set(title="(b) Raw-CV selected trends",xlabel="$x$",ylabel="Value");b.legend(ncol=2,frameon=False,fontsize=6.5)
c.set(title="(c) Selected leverage diagonals",xlabel="$x$",ylabel="Leverage")
e.set(title="(d) Original-unit CV profiles",xlabel="Normalized smoothness $S$",ylabel="CV MSE")
for ax in axes.flat: ax.grid(alpha=.14);ax.set_axisbelow(True)
save(fig,A/"weighted_geometry")
csvout(A/"profiles.csv",profile)
csvout(A/"example.csv",[dict(x=x[i],y=y[i],truth=truth[i],variance=v[i],estimated_variance=vhat[i],
   **{f"weight_{k}":weights[k][i] for k in POLICIES},**{f"fit_{k}":fits[k][1]["CV_raw"]["fit"][i] for k in POLICIES}) for i in range(N)])
def group(signal,noise,policy,criterion):
    return np.array([r["mse"] for r in rows if (r["signal"],r["noise"],r["weight"],r["criterion"])==(signal,noise,policy,criterion)])
summary=[];contrasts=[]
for signal in signals:
    for noise in variances:
        for policy in POLICIES:
            for criterion in NAMES:
                mse=group(signal,noise,policy,criterion)
                summary.append(dict(signal=signal,noise=noise,weight=policy,criterion=criterion,rmse=float(np.sqrt(mse.mean())),mean_mse=float(mse.mean())))
        baseline=group(signal,noise,"Unit","CV_raw")
        for policy in POLICIES[1:]:
            delta=group(signal,noise,policy,"CV_raw")-baseline
            rng=np.random.default_rng(811)
            boot=delta[rng.integers(0,100,size=(2000,100))].mean(axis=1)
            lo,hi=np.quantile(boot,[.025,.975])
            contrasts.append(dict(signal=signal,noise=noise,weight=policy,delta=float(delta.mean()),lo=float(lo),hi=float(hi)))
csvout(B/"summary.csv",summary);csvout(B/"paired_contrasts.csv",contrasts)
fig,axes=plt.subplots(2,2,figsize=(7.15,5.4),layout="constrained")
short=("CV raw","CV W","GCV","SURE raw","SURE W","SURE plug","AICc","Oracle")
for ax,(signal,noise) in zip(axes.flat,[(s,v) for s in signals for v in variances]):
    for j,policy in enumerate(POLICIES):
        vals=[np.sqrt(group(signal,noise,policy,k).mean()) for k in NAMES]
        ax.plot(np.arange(len(NAMES)),vals,color=colors[(4,2,5,6)[j]],marker=("o","s","^","D")[j],ms=3,lw=1,label=policy)
    ax.set_xticks(range(len(NAMES)),short,rotation=45,ha="right")
    ax.set(title=f"{signal} / {noise}",ylabel="Pooled raw RMSE");ax.grid(alpha=.14)
axes.flat[0].legend(ncol=2,frameon=False)
save(fig,B/"paired_risk")
def texrow(signal,noise,policy):
    vals=[np.sqrt(group(signal,noise,policy,k).mean()) for k in NAMES]
    return " & ".join([signal,noise,policy,*[f"{v:.4f}" for v in vals]])+r"\\"
table=[r"\begin{table*}[t]",r"\centering\footnotesize",r"\caption{Pooled original-unit RMSE over 100 paired realizations per scenario. W denotes weighted loss; plug-in SURE uses independently calibrated variance. Oracle uses true signal.}",r"\label{tab:results}",r"\setlength{\tabcolsep}{2.5pt}",r"\begin{tabular}{@{}lllrrrrrrrr@{}}",r"\toprule",r"Signal & Noise & Fidelity & CV raw & CV W & GCV & SURE raw & SURE W & Plug-in & AICc & Oracle\\",r"\midrule"]
for signal in signals:
    for noise in variances:
        table.extend(texrow(signal,noise,policy) for policy in POLICIES);table.append(r"\addlinespace[2pt]")
table.extend([r"\bottomrule",r"\end{tabular}",r"\end{table*}"])
(B/"results_table.tex").write_text("\n".join(table)+"\n",encoding="utf-8")
lines=["Table~\\ref{tab:results} reports all combinations. For raw CV, paired differences in realized MSE from unit fidelity are as follows (negative favors the alternative):"]
for r in contrasts:
    if r["noise"]=="Heterogeneous":
        lines.append("{} / {} weights: {:.4f} (95\\% interval [{:.4f}, {:.4f}]).".format(r["signal"],r["weight"].lower(),r["delta"],r["lo"],r["hi"]))
lines.append("Intervals describe seed-to-seed uncertainty under these fixed designs, not general superiority. Known weights coincide with unit weights for constant noise. Full per-seed results are archived.")
(B/"findings.tex").write_text(" ".join(lines)+"\n",encoding="utf-8")
for p in (A,B):
    manifest=dict(source=os.getenv("GITHUB_SHA","local"),runner=os.getenv("RUNNER_NAME","local"),numpy=np.__version__,scipy=scipy.__version__,awesomefigures=getattr(af,"__version__","unknown"),font=Path(font).name,files={q.name:hashlib.sha256(q.read_bytes()).hexdigest() for q in p.iterdir() if q.is_file() and q.name!="manifest.json"})
    (p/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print("Completed",len(rows),"selections",flush=True)
