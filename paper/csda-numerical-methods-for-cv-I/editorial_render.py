"""Replot frozen illustration CSVs only; never regenerate observations or selections."""
import csv
import json
import hashlib
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE/"editorial_outputs"
OUT.mkdir(exist_ok=True)
SINE = HERE/"figures/cv_noisy_sine"
EXP = HERE/"experiments/experiment003/outputs"
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix",
    "font.size":8,"axes.titlesize":9,"axes.labelsize":9,"legend.fontsize":7,
    "xtick.labelsize":8,"ytick.labelsize":8,"pdf.fonttype":42,"ps.fonttype":42,
    "axes.spines.top":False,"axes.spines.right":False})
colors = ["#E69F00","#009E73","#0072B2","#D55E00","#CC79A7","#56B4E9"]

def read(path):
    return np.genfromtxt(path,delimiter=",",names=True,encoding="utf-8")

def save(fig, name):
    for ext in ("pdf","svg","png"):
        fig.savefig(OUT/f"{name}.{ext}",dpi=240)
    plt.close(fig)

z=read(SINE/"cv_series.csv")
prof=read(SINE/"cv_profile.csv")
meta=json.loads((SINE/"cv_noisy_sine.json").read_text())
fig,(ax,bx)=plt.subplots(1,2,figsize=(7.15,3.1),layout="constrained")
ax.scatter(z["x"],z["y"],s=10,c="#9da4aa",label="Observations",zorder=2)
ax.plot(z["x"],z["signal"],"--",c="#222222",lw=1.2,label="Generating signal")
ax.plot(z["x"],z["first_minimum_fit"],c=colors[3],lw=1.1,label="First minimum")
ax.plot(z["x"],z["second_minimum_fit"],c=colors[2],lw=1.5,label="Second minimum")
ax.set(title="(a) Competing fits",xlabel="$x$",ylabel="Value")
ax.legend(loc="upper center",bbox_to_anchor=(.5,-.22),ncol=2,frameon=False)
bx.plot(prof["smoothness"],prof["cv_rmse"],c="#222222",lw=1.4)
for i,r in enumerate(meta["stationary_points"]):
    s,v=r["smoothness"],r["cv_rmse"]
    bx.scatter(s,v,c=[colors[3],"#777777",colors[2]][i],s=20,zorder=3)
    bx.annotate(f"{s:.4f}, {v:.4f}",(s,v),xytext=[(0,-13),(0,11),(-5,13)][i],
                textcoords="offset points",ha="right" if i==2 else "center",fontsize=7)
bx.set(title="(b) Detected stationary points",xlabel="Normalized smoothness $s$",ylabel="CV RMSE",
       xlim=(-.015,1.015),ylim=(.40,.635))
for ax in (ax,bx): ax.grid(alpha=.15)
save(fig,"sine")
curve=read(EXP/"forecast_curve.csv")
pr=read(EXP/"profiles.csv")
with (EXP/"series.csv").open(newline="",encoding="utf-8") as f: data=list(csv.DictReader(f))
with (EXP/"all_order_selections.csv").open(newline="",encoding="utf-8") as f:
    selected={int(r["degree"]):r for r in csv.DictReader(f) if r["criterion"]=="CV"}
x=np.array([float(r["x"]) for r in data])
y=np.array([float(r["observation"]) for r in data])
train=np.array([r["partition"]=="train" for r in data])
x0=x[train][-1]
fig,axes=plt.subplots(2,2,figsize=(7.15,5.6),layout="constrained")
a,b,c,e=axes.flat
for ax in (a,b):
    ax.axvspan(x0,7,color="#dddddd",alpha=.3)
    ax.axvline(x0,c="#777777",ls=":",lw=.8)
    ax.scatter(x[train],y[train],s=9,c="#a0a7af",label="Training")
    ax.scatter(x[~train],y[~train],s=13,facecolors="none",edgecolors="#555555",label="Held out")
    ax.plot(curve["x"],curve["generating_signal"],c="#222222",lw=1.2,label="Signal")
    for p,col in enumerate(colors):
        ax.plot(curve["x"],curve[f"p{p}_cv_selected"],c=col,lw=1.25,label=f"$p={p}$")
    ax.set(xlabel="$x$",ylabel="Value")
a.set(title="(a) Historical fits and continuations",xlim=(0,7))
b.set(title="(b) Future region",xlim=(x0-.12,7),ylim=(-.8,1.35))
handles,labels=a.get_legend_handles_labels()
a.legend(handles,labels,ncol=3,frameon=False,loc="lower left",fontsize=6.5)
for p,col in enumerate(colors):
    z=pr[pr["polynomial_degree"]==p]
    finite=np.isfinite(z["smoothness"]) & np.isfinite(z["CV"]) & (z["CV"]>=0)
    z=z[finite]
    order=np.argsort(z["smoothness"])
    c.plot(z["smoothness"][order],np.sqrt(z["CV"][order]),c=col,lw=1.15)
    s=float(selected[p]["smoothness"]); v=float(selected[p]["cv_rmse"])
    c.scatter(s,v,c=col,s=14,zorder=4)
c.set(title="(c) CV profiles and selected fits",xlabel="Normalized smoothness $s$",ylabel="CV RMSE",xlim=(0,1))
for p,col in enumerate(colors):
    e.bar(p-.19,float(selected[p]["trend_rmse"]),.35,color="#0072B2",label="Historical signal" if p==0 else None)
    e.bar(p+.19,float(selected[p]["forecast_signal_rmse"]),.35,color="#D55E00",label="Future signal" if p==0 else None)
e.set(title="(d) Signal RMSE",xlabel="Polynomial degree $p$",ylabel="RMSE",xticks=range(6))
e.legend(frameon=False,loc="upper left")
for ax in axes.flat: ax.grid(alpha=.15); ax.set_axisbelow(True)
save(fig,"order_forecast")
inputs=[SINE/"cv_series.csv",SINE/"cv_profile.csv",SINE/"cv_noisy_sine.json",
        EXP/"forecast_curve.csv",EXP/"profiles.csv",EXP/"series.csv",EXP/"all_order_selections.csv"]
(OUT/"manifest.json").write_text(json.dumps({"inputs":{str(f.relative_to(HERE)):hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs},
    "outputs":{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in OUT.iterdir() if f.name!="manifest.json"}},indent=2)+"\n")
