"""Experiment003: fixed-s risk calibration using immutable Experiment002 observations."""
from pathlib import Path
import csv,json,hashlib,os
import numpy as np
import scipy
import pandas as pd
from weighted import WeightedPLS
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import awesomefigures as af
from matplotlib import font_manager

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"experiment002"/"outputs"/"realizations.csv"
OUT=HERE/"experiment003"/"outputs"
OUT.mkdir(parents=True,exist_ok=True)
df=pd.read_csv(SOURCE)
assert len(df)==32000
S=np.unique(np.r_[np.linspace(0,1,51),.925,.95,.975,.985,.99,.995,.999])
policies=("Unit","Known","Calibrated","Reversed")
rows=[]
def norm(w):return w/w.mean()
for (signal,noise,seed),g in df.groupby(["signal","noise","seed"],sort=False):
    if noise!="Heterogeneous":continue
    g=g.sort_values("i")
    y,theta,v,vhat=[g[k].to_numpy() for k in ("y","truth","variance","shrunk_variance")]
    n=len(y)
    for policy,weights in zip(policies,(np.ones(n),norm(1/v),norm(1/vhat),norm(1/v[::-1]))):
        obj=WeightedPLS(weights)
        t=np.array([obj.inverse(s) for s in S])
        F=obj.weights(t)
        sc,fit,a,s=obj.evaluate(t,y,v,vhat,theta)
        # Deterministic conditional expected quadratic risk, no noise Monte Carlo
        # inside the expectation. V is in whitened coordinates.
        bias=-((F*(obj.V.T@(obj.p*theta)))@obj.V.T)/obj.p
        J=obj.V.T@((weights*v)[:,None]*obj.V)
        for metric,m in (("Raw",np.ones(n)),("Weighted",weights)):
            G=obj.V.T@((m/weights)[:,None]*obj.V)
            var=(np.sum(m*v)-2*a@(m*v)+np.einsum("ij,jk,ik->i",F,G*J,F))/n
            exact=np.mean(bias*bias*m,axis=1)+var
            actual=np.mean((fit-theta)**2*m,axis=1)
            known=sc[:,3 if metric=="Raw" else 4]
            cv=sc[:,0 if metric=="Raw" else 1]-np.mean(m*v)
            plug=(np.mean((y-fit)**2*m+vhat*m*(1-2*a),axis=1))
            for i,target in enumerate(S):
                rows.append(dict(signal=signal,seed=int(seed),weight=policy,metric=metric,S=float(target),
                        exact_risk=float(exact[i]),realized_loss=float(actual[i]),sure=float(known[i]),
                        plugin=float(plug[i]),cv_adjusted=float(cv[i])))
            # independently validate full H at five target values
            if seed==0:
                for i in (0,len(S)//4,len(S)//2,len(S)-2,len(S)-1):
                    H=(np.eye(n)-(obj.V*F[i])@obj.V.T)*obj.p[None,:]/obj.p[:,None]
                    direct=np.mean(((H@theta-theta)**2+(H*H)@v)*m)
                    np.testing.assert_allclose(direct,exact[i],atol=2e-12,rtol=2e-10)
raw=pd.DataFrame(rows)
assert len(raw)==2*100*4*2*len(S)
raw.to_csv(OUT/"fixed_s_seed_results.csv",index=False)
groups=["signal","weight","metric","S"]
metrics=["exact_risk","realized_loss","sure","plugin","cv_adjusted"]
summary=raw.groupby(groups,as_index=False)[metrics].mean()
for label in ("sure","plugin","realized_loss"):
    raw[label+"_difference"]=raw[label]-raw["exact_risk"]
    stat=raw.groupby(groups)[label+"_difference"].agg(["mean","std","count"]).reset_index()
    stat[label+"_bias"]=stat["mean"]
    stat[label+"_se"]=stat["std"]/np.sqrt(stat["count"])
    summary=summary.merge(stat[groups+[label+"_bias",label+"_se"]],on=groups)
summary.to_csv(OUT/"fixed_s_summary.csv",index=False)
af.set_style("elegante",palette="okabe-ito",font="STIXGeneral",use_tex=False,rasterize=False)
font=font_manager.findfont("STIXGeneral",fallback_to_default=False)
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
    "axes.titlesize":10,"axes.labelsize":9,"legend.fontsize":7.2,"pdf.fonttype":42,"svg.fonttype":"none"})
c=af.color_palette("okabe-ito",as_hex=True)
fig,axes=plt.subplots(2,2,figsize=(7.15,5.2),layout="constrained")
for ax,(policy,metric) in zip(axes.flat,[(w,m) for w in ("Known","Calibrated") for m in ("Raw","Weighted")]):
    d=summary[(summary.signal=="Peak")&(summary.weight==policy)&(summary.metric==metric)].sort_values("S")
    ax.plot(d.S,d.exact_risk,color="#222222",lw=1.8,label="Exact conditional risk",marker="")
    ax.plot(d.S,d.realized_loss,color=c[4],ls=":",label="Realized mean loss",marker="")
    ax.plot(d.S,d.sure,color=c[2],ls="--",label="Known-covariance SURE",marker="")
    ax.plot(d.S,d.plugin,color=c[5],ls="-.",label="Plug-in SURE",marker="")
    ax.set(xlim=(.65,1),title=f"{policy} fidelity / {metric.lower()} loss",xlabel="Normalized smoothness $S$",ylabel="Mean squared loss")
    ax.grid(alpha=.14)
axes.flat[0].legend(loc="best",frameon=False,fontsize=6.8)
for ext in ("pdf","svg","png"):
    af.save_figure(fig,OUT/f"risk_calibration.{ext}",dpi=240 if ext=="png" else 160)
plt.close(fig)
# A fixed target, not chosen by minimum apparent bias.
point=summary[(summary.signal=="Peak")&(summary.S==.95)&(summary.weight.isin(["Known","Calibrated"]))]
assert len(point)==4
lines=[r"\begin{table}[t]",r"\centering\footnotesize",r"\caption{Fixed-$s$ risk calibration at $s=0.95$ for the heterogeneous peak signal. Mean SURE minus exact conditional risk; Monte Carlo standard errors in parentheses.}",r"\label{tab:calibration}",r"\begin{tabular}{@{}llrr@{}}",r"\toprule",r"Fidelity & Loss & Known $C$ & Plug-in\\",r"\midrule"]
for _,q in point.iterrows():
    lines.append("{} & {} & {:.4f} ({:.4f}) & {:.4f} ({:.4f})".format(q.weight,q.metric,q.sure_bias,q.sure_se,q.plugin_bias,q.plugin_se)+r"\\")
lines.extend([r"\bottomrule",r"\end{tabular}",r"\end{table}"])
(OUT/"calibration_table.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(point[["weight","metric","exact_risk","sure_bias","sure_se","plugin_bias","plugin_se"]].to_string(index=False))
manifest=dict(source=os.getenv("GITHUB_SHA","local"),runner=os.getenv("RUNNER_NAME","local"),source_csv_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),font=Path(font).name,targets=S.tolist(),files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name!="manifest.json"})
(OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
