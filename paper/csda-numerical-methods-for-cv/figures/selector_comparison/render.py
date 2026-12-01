"""Render the fixed selector comparison and verify archived numerical results."""
from pathlib import Path
import csv
import runpy
import json
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
paper = here.parent.parent
archive = paper/"provenance"/"selector-comparison"
ns = runpy.run_path(str(archive/"compare_selectors.py"))
x,tau,y = [ns[k] for k in ("x","tau","y")]
rho,V,z = [ns[k] for k in ("rho","V","z")]
stats,results = ns["stats"],ns["results"]
frozen = np.loadtxt(paper/"figures/cv_noisy_sine/cv_series.csv",
                    delimiter=",",skiprows=1)
np.testing.assert_allclose(y,frozen[:,2],atol=1e-12)
with (archive/"selector_comparison.csv").open() as f:
    archived = list(csv.DictReader(f))
for a in archived:
    key = a["criterion"]
    if a["classification"] in ("other_local_minimum","interior_local_minimum_not_global"):
        row = min(results[key]["local_minima"],key=lambda v:abs(v["S"]-float(a["S"])))
    else:
        row = results[key]["selected"]
    for k1,k2 in [("S","S"),("lambda","penalty"),("trend_rmse","trend_RMSE"),("cv_rmse","CV_RMSE")]:
        np.testing.assert_allclose(row[k2],float(a[k1]),rtol=5e-6,atol=1e-8)
assert len(results["CV"]["local_minima"]) == len(results["GCV"]["local_minima"]) == 2
keys=["CV","GCV","AICc_RSS","BIC_RSS","SURE_known_sigma","realized_oracle"]
labels=["CV","GCV","AICc","BIC (local)","SURE","Oracle"]
colors=["#0072B2","#009E73","#E69F00","#CC79A7","#D55E00","#333333"]
styles=["-","--","-.",":","--",":"]
rows=[results[k]["selected"] if k!="BIC_RSS" else results[k]["local_minima"][0] for k in keys]
fits=[]
for row in rows:
    w=1/(1+np.exp(-row["log_lambda"])/rho)
    fits.append(y-V@(w*z))
ss=np.linspace(.94,.987,400)
risk=[]
for s in ss:
    odds=s/(1-s)
    t=brentq(lambda t:stats(t)[6]-s,np.log(odds/rho.max()),np.log(odds/rho.min()))
    risk.append(np.sqrt(stats(t)[5]))
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8,
    "axes.labelsize":8,"xtick.labelsize":7,"ytick.labelsize":7,
    "legend.fontsize":7,"axes.spines.top":False,"axes.spines.right":False,
    "pdf.fonttype":42,"ps.fonttype":42,"figure.facecolor":"white"})
fig,(ax,bx)=plt.subplots(1,2,figsize=(7.15,3.25),layout="constrained")
ax.scatter(x,y,s=10,color="#A3A9B3",alpha=.65,label="Observations")
ax.plot(x,tau,color="#333333",lw=1.8,label="True signal")
for label,co,ls,fit in zip(labels,colors,styles,fits):
    ax.plot(x,fit,color=co,ls=ls,lw=1.15,label=label)
ax.set(xlabel="$x$",ylabel="Value",title="(a) Selected trends")
ax.legend(frameon=False,ncol=2,loc="lower left",fontsize=6.5)
bx.plot(ss,risk,color="#64748b",lw=1.4,label="Realized trend RMSE")
for label,co,row in zip(labels,colors,rows):
    bx.scatter(row["S"],row["trend_RMSE"],color=co,s=25,label=label,zorder=4,
               edgecolor="white",linewidth=.4)
bx.set(xlabel="Normalized smoothness $S$",ylabel="Trend RMSE",
       title="(b) Accuracy against the known signal")
bx.legend(frameon=False,ncol=2,loc="upper left",fontsize=6.5)
for a in (ax,bx): a.grid(alpha=.16,lw=.5)
for ext in ("pdf","png","svg"): fig.savefig(here/f"selector_comparison.{ext}",dpi=220)
plt.close(fig)
np.savetxt(here/"selected_fits.csv",np.column_stack([x,tau,y,*fits]),delimiter=",",
           header="x,signal,y,CV,GCV,AICc,BIC_local,SURE,oracle",comments="")
np.savetxt(here/"trend_risk_profile.csv",np.column_stack([ss,risk]),delimiter=",",
           header="smoothness,trend_rmse",comments="")
print("Frozen selector table verified; comparison figure generated.")
