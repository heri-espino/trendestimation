"""Validate frozen records and derive the Part I.2 adaptive table without rerunning benchmarks."""
import csv
from pathlib import Path
from collections import Counter
import json
import hashlib
ROOT=Path(__file__).resolve().parent
def rows(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify(folder):
    manifest=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,expected in manifest["hashes"].items():
        content=(folder/name).read_bytes()
        alternatives=[content]
        if Path(name).suffix in {".csv",".tex",".json",".svg"}:
            lf=content.replace(b"\r\n",b"\n")
            alternatives.extend([lf,lf.replace(b"\n",b"\r\n")])
        if not any(hashlib.sha256(x).hexdigest()==expected for x in alternatives):
            raise RuntimeError(f"Frozen asset mismatch: {folder/name}")
    return manifest
e8=ROOT/"experiments/experiment008/outputs"
e9=ROOT/"experiments/experiment009/outputs"
verify(e8);verify(e9)
assert len(rows(e8/"raw_timings.csv"))==144
assert len(rows(e8/"optimizer_raw.csv"))==216
raw=rows(e9/"raw.csv")
summary=rows(e9/"summary.csv")
assert len(raw)==192 and len(summary)==64
assert sum(int(x["full_valid"]) for x in summary)==168
assert sum(int(x["selected_fit_valid"]) for x in summary)==192
assert sum(int(x["score_failures"]) for x in summary)==48
assert len(rows(e9/"evaluations.csv"))==7746
out=ROOT/"generated";out.mkdir(exist_ok=True)
lines=[r"\begin{table*}[t]",r"\centering\small",
r"\caption{Median adaptive elapsed times (ms), three paired seeds per cell. B denotes bounded Brent; N denotes safeguarded Newton. Asterisks indicate partial-domain searches, not validated complete-domain runtimes.}",
r"\label{tab:adaptive}",r"\begin{tabular}{@{}rlrrrrrrrr@{}}",r"\toprule",
r"$n$ & Criterion & \multicolumn{2}{c}{SVD} & \multicolumn{2}{c}{Right-only} & \multicolumn{2}{c}{Gram} & \multicolumn{2}{c}{Banded}\\",
r" & & B & N & B & N & B & N & B & N\\",r"\midrule"]
for n in (64,128,256,512):
    for c in ("cv","gcv"):
        cells=[str(n),c.upper()]
        for b in ("SVD","Right","Gram","Banded"):
            for o in ("Brent-bounded","Newton"):
                row,=[x for x in summary if int(x["n"])==n and x["criterion"]==c and x["backend"]==b and x["optimizer"]==o]
                cells.append(f'{float(row["median_elapsed_ms"]):.2f}'+(r"$^*$" if int(row["full_valid"])<int(row["attempts"]) else ""))
        lines.append(" & ".join(cells)+r"\\")
lines += [r"\bottomrule",r"\end{tabular}",r"\end{table*}"]
(out/"adaptive_table.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("Frozen data verified; 192 adaptive searches, 168 full, 192 selected-fit valid, 48 rejected attempts.")


# Recreate the exact design inputs, not the timed searches. Source:
# faf955051fa7377e07aebd3f7c4e51e1e1ecb923, experiment005/run.py, data().
import numpy as np
import scipy
from scipy.stats import beta
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import platform
e10=ROOT/"experiments/experiment010/outputs"
m10=verify(e10)
assert m10["searches"]==1344 and m10["score_attempts"]==58717
assert m10["status_counts"]=={"ok":1176,"partial_domain":168}
assert len(rows(e10/"raw.csv"))==1344
assert len(rows(e10/"evaluations.csv"))==58717
assert len(rows(e10/"failed_evaluations.csv"))==336
# Verify derived artifacts too, without modifying the frozen manifest.
for name,expected in m10["derived_hashes"].items():
    content=(e10/name).read_bytes()
    alternatives=[content]
    if Path(name).suffix in {".csv",".tex",".json",".svg"}:
        lf=content.replace(b"\r\n",b"\n")
        alternatives.extend([lf,lf.replace(b"\n",b"\r\n")])
    assert any(hashlib.sha256(x).hexdigest()==expected for x in alternatives),name
assert np.__version__==m10["numpy"] and scipy.__version__==m10["scipy"],"Reproduction environment version mismatch"
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
    "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
fig,axes=plt.subplots(2,2,figsize=(7.15,4.75),layout="constrained",sharex=True,sharey=True)
records=[]
for n,ax in zip(m10["n"],axes.flat):
    x=np.linspace(0,1,n)
    f=.6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)
    for seed in m10["seeds"]:
        eps=np.random.default_rng(seed).normal(size=n)
        y=f+.5*eps
        records.extend(dict(n=n,seed=seed,i=i+1,x=a,signal=b,epsilon=c,observation=d)
                       for i,(a,b,c,d) in enumerate(zip(x,f,eps,y)))
        if seed==101:
            ax.scatter(x,y,s=8,color="#999999",alpha=.75,label="Observations",linewidths=0)
            ax.plot(x,f,color="#0072B2",lw=1.5,label="Latent signal")
    ax.set(title=f"$n={n}$",xlabel="$x$",ylabel="$y$")
handles,labels=axes[0,0].get_legend_handles_labels()
fig.legend(handles,labels,loc="outside upper center",ncol=2,frameon=False)
for ext in ("pdf","svg","png"):fig.savefig(out/f"benchmark_series.{ext}",dpi=240)
plt.close(fig)
assert len(records)==2880
with (out/"benchmark_series.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
(out/"benchmark_series_manifest.json").write_text(json.dumps({
    "purpose":"Regenerated deterministic benchmark inputs, not new timing results",
    "generator_source":m10["reference_source"],"numpy":np.__version__,"scipy":scipy.__version__,
    "n":m10["n"],"seeds":m10["seeds"],"sigma":0.5,"rows":len(records),
    "hashes":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.glob("benchmark_series.*")}
},indent=2)+"\n",encoding="utf-8")
print("Experiment010 frozen outputs and derived assets verified; benchmark inputs regenerated for illustration only.")
