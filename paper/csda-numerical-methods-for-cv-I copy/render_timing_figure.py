"""Render the archived Experiment004 timings without running any benchmark."""
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator, FuncFormatter
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "experiments/experiment004/outputs"
RAW = SOURCE / "raw_timings.csv"
OUT = HERE / "timing_figure"
CASES = ((64,2),(256,2),(256,3),(1024,2))
METHODS = ("SVD","Gram","Banded")
CRITERIA = ("cv","gcv")
COLORS = {"cv":"#0072B2","gcv":"#D55E00"}

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    manifest = json.loads((SOURCE/"manifest.json").read_text(encoding="utf-8"))
    assert digest(RAW) == manifest["hashes"]["raw_timings.csv"]
    groups = defaultdict(dict)
    with RAW.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == manifest["attempted"] == manifest["valid"] == 72
    for row in rows:
        assert row["status"] == "ok"
        key = (int(row["n"]), int(row["d"]), row["method"], row["criterion"])
        seed = int(row["seed"])
        value = float(row["total_ms"])
        assert np.isfinite(value) and value > 0 and seed not in groups[key]
        groups[key][seed] = value
    expected = {(n,d,m,c) for n,d in CASES for m in METHODS for c in CRITERIA}
    assert set(groups) == expected and all(set(g)=={101,102,103} for g in groups.values())
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix",
        "font.size":9,"axes.titlesize":10,"axes.labelsize":9,"xtick.labelsize":9,
        "ytick.labelsize":8,"legend.fontsize":9,"pdf.fonttype":42,"ps.fonttype":42,
        "svg.fonttype":"none","axes.spines.top":False,"axes.spines.right":False,
        "figure.facecolor":"white","axes.facecolor":"white"})
    fig, axes = plt.subplots(2,2,figsize=(7.15,5.2),layout="constrained")
    for k, ((n,d),ax) in enumerate(zip(CASES,axes.flat)):
        for m_idx,m in enumerate(METHODS):
            for c_idx,c in enumerate(CRITERIA):
                center = m_idx + (-.19 if c_idx==0 else .19)
                vals = np.array([groups[n,d,m,c][s] for s in (101,102,103)])
                logs = np.log10(vals)
                color = COLORS[c]
                if np.ptp(logs)>1e-12:
                    v = ax.violinplot(logs,positions=[center],widths=.34,
                        showmeans=False,showmedians=False,showextrema=False,points=100)
                    for body in v["bodies"]:
                        body.set_facecolor(color)
                        body.set_edgecolor(color)
                        body.set_alpha(.27)
                        body.set_linewidth(.7)
                # Compute box statistics in original runtime units, then map them
                # to the log coordinate (so quartiles match raw-data quantiles).
                q1,med,q3=np.quantile(vals,[.25,.5,.75])
                stats=dict(q1=np.log10(q1),med=np.log10(med),q3=np.log10(q3),
                           whislo=logs.min(),whishi=logs.max(),fliers=[])
                ax.bxp([stats],positions=[center],widths=.10,patch_artist=True,
                    showfliers=False,manage_ticks=False,
                    boxprops={"facecolor":"white","edgecolor":color,"linewidth":.9,"zorder":3},
                    medianprops={"color":"#222222","linewidth":1.0,"zorder":4},
                    whiskerprops={"color":color,"linewidth":.8},
                    capprops={"color":color,"linewidth":.8})
                ax.scatter(center+np.array([-.06,0,.06]),logs,s=13,
                    facecolors=color,edgecolors="white",linewidths=.35,zorder=5)
        ax.set(title=f"({chr(97+k)}) $n={n},\\ d={d}$",xticks=range(3),
               xticklabels=METHODS,xlim=(-.55,2.55))
        ax.set_ylabel("Total runtime (ms)")
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda t,_: f"{10**t:.3g}"))
        ax.grid(axis="y",alpha=.18,linewidth=.5)
        ax.set_axisbelow(True)
        ax.margins(y=.13)
    fig.legend(handles=[Patch(facecolor=COLORS[c],edgecolor=COLORS[c],alpha=.55,
                               label=c.upper()) for c in CRITERIA],
               loc="outside upper center",ncol=2,frameon=False)
    OUT.mkdir(exist_ok=True)
    for ext in ("pdf","svg","png"):
        fig.savefig(OUT/f"timing_violin_boxplot.{ext}",dpi=260)
    plt.close(fig)
    result={"raw_sha256":digest(RAW),"n_observations":len(rows),
            "n_groups":len(groups),"observations_per_group":3,
            "kde_coordinate":"log10(total_ms)","quartiles":"raw runtime scale",
            "matplotlib":matplotlib.__version__,"numpy":np.__version__,
            "outputs":{f.name:digest(f) for f in sorted(OUT.glob("timing_violin_boxplot.*"))}}
    (OUT/"manifest.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print("Verified 72 archived observations in 24 matched groups; rendered figure only.")

if __name__=="__main__":
    main()
