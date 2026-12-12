"""Hash-check completed Experiment010 and generate article figures."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter,NullLocator
HERE=Path(__file__).resolve().parent;OUT=HERE/"outputs";PAPER=HERE.parents[1]
manifest=json.loads((OUT/"manifest.json").read_text())
for name,expected in manifest["hashes"].items():
    assert hashlib.sha256((OUT/name).read_bytes()).hexdigest()==expected,name
with (OUT/"raw.csv").open(newline="",encoding="utf-8") as f:rows=list(csv.DictReader(f))
assert len(rows)==1344
ns=manifest["n"];methods=("Right","Gram","Banded","SVD");opts=manifest["optimizers"]
def median(g,k):
    v=[float(z[k]) for z in g if z[k]!=""]
    return float(np.median(v)) if v else float("nan")
summary=[]
for c in manifest["criteria"]:
    for s in manifest["coordinates"]:
        for n in ns:
            for m in methods:
                for o in opts:
                    g=[z for z in rows if (z["criterion"],z["coordinate"],int(z["n"]),z["backend"],z["optimizer"])==(c,s,n,m,o)]
                    assert len(g)==3
                    v=[z for z in g if z["status"]=="ok"]
                    summary.append(dict(criterion=c,coordinate=s,n=n,backend=m,optimizer=o,
                        attempts=3,fully_valid=len(v),median_elapsed_ms=median(g,"elapsed_ms"),
                        median_valid_ms=median(v,"total_ms"),median_inverse_ms=median(g,"inverse_ms"),
                        median_score_attempts=median(g,"score_attempts"),median_derivative_calls=median(g,"derivative_calls"),
                        median_smoothness_evaluations=median(g,"smoothness_evaluations"),median_gap_pct=median(v,"gap_pct"),
                        failed_attempts=sum(int(z["score_failed"]) for z in g),fallbacks=sum(int(z["fallbacks"]) for z in g)))
with (OUT/"summary.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":8.5,"pdf.fonttype":42,
    "svg.fonttype":"none","axes.spines.top":False,"axes.spines.right":False})
colors=("#555555","#0072B2","#56B4E9","#009E73","#E69F00","#CC79A7","#D55E00")
markers=("o","s","^","D","v","P","X")
lines=[r"\subsection{Crossed numerical backend and optimizer comparison}",
r"Experiment010 extends the preceding designs to four backends, seven optimization algorithms, CV and GCV, and both log-penalty and normalized-smoothness coordinates. The same three seeds, four sample sizes, fixed difference order and finite penalty interval are used, yielding 1,344 one-shot searches. Two-sided SVD serves as a control for right-only SVD. Grid-100 evaluates 100 equally spaced candidates in the chosen coordinate; all refiners share a 20-point scan followed by refinement of finite valleys. Bounded Brent minimizes scores directly; Brent root, Newton, secant and bisection seek stationary roots. L-BFGS-B uses the gradient. Failed derivative refinements fall back to bounded Brent.",
r"The spectral backends use analytical derivatives, transformed by the chain rule in smoothness. Banded uses finite differences in the actual coordinate, with step $10^{-3}$ in log-penalty and $10^{-3}$ times the interval width in smoothness. The same finite smoothness endpoints are obtained from the independent reference spectrum before timing. Each backend inverts its own map, including selected-inverse trace calls for Banded; no spectral basis is borrowed for its inversion. All inversion and score-probe costs are timed. Successful candidate scores and the selected fit are independently checked against SVD outside the timed region, using the unchanged parity and KKT thresholds. Full validity concerns attempted evaluations, not a certificate over the continuum.",
f"Of the 1,344 searches, {sum(z['status']=='ok' for z in rows):,} are fully valid. There are {sum(int(z['score_failed']) for z in rows):,} rejected score attempts out of {manifest['score_attempts']:,}. Hollow markers in the following figures identify groups that include incomplete or numerically invalid searches; their elapsed times are not validated complete-search speedups.",
r"\begin{table*}[t]\centering\small\caption{Experiment010 validity by backend and coordinate, 168 searches per row.}\label{tab:exp010-valid}\begin{tabular}{@{}llrrrr@{}}\toprule",
r"Backend & Coordinate & Fully valid & Partial & Other & Fallbacks\\\midrule"]
for m in methods:
    for s in manifest["coordinates"]:
        g=[z for z in rows if z["backend"]==m and z["coordinate"]==s]
        full=sum(z["status"]=="ok" for z in g);part=sum(z["status"] in ("partial_domain","refinement_partial") for z in g)
        lines.append(" & ".join([m,s,str(full),str(part),str(len(g)-full-part),str(sum(int(z["fallbacks"]) for z in g))])+r"\\")
lines.append(r"\bottomrule\end{tabular}\end{table*}")
for c in manifest["criteria"]:
    for s in manifest["coordinates"]:
        fig,axes=plt.subplots(2,2,figsize=(7.15,5.15),layout="constrained")
        for ax,m in zip(axes.flat,methods):
            for o,col,mk in zip(opts,colors,markers):
                g=[z for z in summary if (z["criterion"],z["coordinate"],z["backend"],z["optimizer"])==(c,s,m,o)]
                ax.plot(ns,[z["median_elapsed_ms"] for z in g],color=col,marker=mk,label=o,ms=3,lw=1)
                for z in g:
                    if z["fully_valid"]<3:ax.scatter(z["n"],z["median_elapsed_ms"],marker=mk,facecolor="white",edgecolor=col,s=32,zorder=5)
            ax.set(xscale="log",yscale="log",xticks=ns,xlabel="$n$",ylabel="Elapsed (ms)",title="Right-only SVD" if m=="Right" else m)
            ax.xaxis.set_minor_locator(NullLocator());ax.xaxis.set_major_formatter(ScalarFormatter());ax.grid(alpha=.16)
        handles,labels=axes[0,0].get_legend_handles_labels()
        fig.legend(handles,labels,loc="outside upper center",ncol=4,frameon=False,fontsize=7.3)
        slug=f"{c}_{s}"
        for ext in ("pdf","svg","png"):fig.savefig(OUT/f"runtime_{slug}.{ext}",dpi=240)
        plt.close(fig)
        lines.extend([r"\begin{figure*}[t]\centering",
            r"\includegraphics[width=.94\textwidth]{experiments/experiment010/outputs/runtime_"+slug+r".pdf}",
            r"\caption{Experiment010: "+c.upper()+" in "+s+r" coordinates. Median elapsed times over three paired seeds; hollow markers identify non-fully-valid groups.}",
            r"\label{fig:exp010-"+slug.replace("_","-")+r"}\end{figure*}"])
        wins=Counter()
        for n in ns:
            g=[z for z in summary if (z["criterion"],z["coordinate"],z["n"])==(c,s,n) and z["fully_valid"]==3]
            if g:
                z=min(g,key=lambda z:z["median_valid_ms"]);wins[(z["backend"],z["optimizer"])]+=1
        if wins:lines.append("For "+c.upper()+" in "+s+" coordinates, fastest fully valid median cells across sizes are: "+"; ".join(f"{m} with {o} ({k})" for (m,o),k in wins.items())+". These counts are descriptive.")
lines.append(r"The full summary retains timings, inverse costs, score and derivative counts, gaps and fallbacks. The Banded implementation uses a Python selected-inverse recurrence and finite-difference derivatives; comparisons do not establish universal backend superiority.")
(OUT/"findings.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
manifest["derived_hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name not in manifest["hashes"] and p.name!="manifest.json"}
(OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
main=PAPER/"main.tex";text=main.read_text(encoding="utf-8");marker=r"\section{Discussion and conclusions}";include=r"\input{experiments/experiment010/outputs/findings}"
if include not in text:
    assert text.count(marker)==1
    main.write_text(text.replace(marker,include+"\n\n"+marker),encoding="utf-8")
print("Rendered and integrated Experiment010.",flush=True)
