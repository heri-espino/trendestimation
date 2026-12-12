"""Render-only presentation revision of frozen Experiment014; never time or refit."""
import csv, hashlib, json, math, statistics
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
import numpy as np

HERE=Path(__file__).resolve().parent
DATA=HERE/"outputs"
OUT=HERE/"presentation"
NS=(32,64,128,256,512)
MS=(100,400)
METHODS=("SVD","Right","Gram","Banded","Naive")
LABELS=("SVD","Right-only","Gram","Banded","Naive dense")
COLORS=("#0072B2","#009E73","#CC79A7","#D55E00","#555555")
STYLES={100:dict(marker="o",linestyle="-",alpha=.95),400:dict(marker="s",linestyle="--",alpha=.65)}
def read(name):
    with (DATA/name).open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def check():
    manifest=json.loads((DATA/"manifest.json").read_text(encoding="utf-8"))
    for name,digest in manifest["hashes"].items():
        data=(DATA/name).read_bytes()
        assert digest in (hashlib.sha256(data).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest()),name
    rows=read("raw_timings.csv")
    assert len(rows)==360
    rows=[r for r in rows if r["protocol"]=="strict"]
    assert len(rows)==300
    return rows,manifest
def med(rows,key):
    v=[float(r[key]) for r in rows if r[key]!=""]
    return statistics.median(v) if v else float("nan")
def group(rows,M,n,c,m):
    g=[r for r in rows if int(r["M"])==M and int(r["n"])==n and r["criterion"]==c and r["method"]==m]
    assert len(g)==3
    return g
def status(r):
    return "partial" if not r["total_ms"] else ("valid" if r["status"]=="ok" else "invalid")
def elapsed(g):
    return statistics.median(float(r["total_ms"] or r["elapsed_until_failure_ms"]) for r in g)
def put(name,text):
    (OUT/name).write_text(text.rstrip()+"\n",encoding="utf-8")
def cell(g):
    parts=[]
    for flag,symbol in (("valid",""),("partial",r"$^{*}$"),("invalid",r"$^{\dagger}$")):
        sub=[r for r in g if status(r)==flag]
        if not sub:continue
        count="" if len(sub)==len(g) else f" [{len(sub)}/3]"
        first=med(sub,"first_ms")
        parts.extend([f"{elapsed(sub):.2f}"+symbol+count,"("+f"{first:.2f}"+")" if math.isfinite(first) else "(--)" ])
    return r"\shortstack[r]{"+r"\\".join(parts)+"}"
def table(rows):
    lines=[r"\begin{table*}[pos=!tbp]",r"\centering\small",
        r"\setlength{\tabcolsep}{2.5pt}",
        r"\caption{Median total elapsed time (top) and first-score latency (in parentheses below), in ms. Each method has adjacent columns for $M=100$ and $M=400$; three realizations per cell.}",
        r"\label{tab:matched-timing}",
        r"\resizebox{\textwidth}{!}{%",
        r"\begin{tabular}{@{}rr"+"rr"*5+r"@{}}",r"\toprule",
        r"$n$ & Score & "+" & ".join(r"\multicolumn{2}{c}{"+l+"}" for l in LABELS)+r"\\",
        " ".join(r"\cmidrule(lr){"+f"{3+2*i}-{4+2*i}"+"}" for i in range(5)),
        r" & & "+" & ".join(str(M) for _ in METHODS for M in MS)+r"\\",r"\midrule"]
    for n in NS:
        for c in ("cv","gcv"):
            lines.append(" & ".join([str(n),c.upper()]+[cell(group(rows,M,n,c,m)) for m in METHODS for M in MS])+r"\\")
        if n!=NS[-1]:lines.append(r"\addlinespace[2pt]")
    lines += [r"\bottomrule",r"\end{tabular}}",r"\par\smallskip",
        r"\begin{minipage}{.98\textwidth}\footnotesize",
        r"$^{*}$ Time to termination; $^{\dagger}$ completed but failed numerical parity. Status groups are not pooled. First-score latency includes preparation; shared inverse-map costs are excluded.",
        r"\end{minipage}",r"\end{table*}"]
    put("timing_table.tex","\n".join(lines))
def figure(rows):
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    fig,axes=plt.subplots(2,2,figsize=(7.15,4.65))
    fig.subplots_adjust(left=.10,right=.98,bottom=.09,top=.79,hspace=.48,wspace=.28)
    settings={}
    for key in ("first_ms","elapsed"):
        values=[]
        for M in MS:
            for n in NS:
                for c in ("cv","gcv"):
                    for m in METHODS:
                        g=group(rows,M,n,c,m)
                        if key=="first_ms":values.append(med(g,key))
                        else:
                            values.extend(elapsed([r for r in g if status(r)==flag]) for flag in ("valid","partial","invalid") if any(status(r)==flag for r in g))
        v=np.array(values);v=v[np.isfinite(v)&(v>0)]
        lo,hi=np.log2(v.min()),np.log2(v.max())
        step=max(1,math.ceil((hi-lo)/6))
        ticks=2.**np.arange(math.ceil(lo/step)*step,math.floor(hi/step)*step+1,step)
        settings[key]=(2**(lo-.35),2**(hi+.35),ticks)
    for ax,(letter,c,key) in zip(axes.flat,[(a,c,k) for a,(c,k) in zip("abcd",[(c,k) for k in ("first_ms","elapsed") for c in ("cv","gcv")])]):
        # Draw the translucent grid first, then the opaque grid; hollow
        # squares remain visible even where timings nearly coincide.
        for M in (400,100):
            style=STYLES[M]
            for m,color in zip(METHODS,COLORS):
                for flag in ("valid","partial","invalid"):
                    y=[]
                    for n in NS:
                        g=group(rows,M,n,c,m)
                        if key=="first_ms":v=med(g,key) if flag=="valid" else np.nan
                        else:
                            sub=[r for r in g if status(r)==flag]
                            v=elapsed(sub) if sub else np.nan
                        y.append(v)
                    # Never join observations with different validity states.
                    ax.plot(NS,y,color=color,lw=1.15,ms=4.5 if M==400 else 3.3,
                        markerfacecolor="none" if M==400 or flag!="valid" else color,
                        markeredgewidth=.9,**style)
                    if flag!="valid":
                        ax.plot(NS,y,color=color,linestyle="none",marker="*" if flag=="partial" else "x",
                            ms=4.5,alpha=style["alpha"],markeredgewidth=1.0)
        low,high,ticks=settings[key]
        ax.set_yscale("log",base=2);ax.set_ylim(low,high)
        ax.yaxis.set_major_locator(FixedLocator(ticks))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f"{v:g}"))
        ax.yaxis.set_minor_locator(NullLocator())
        ax.set(xlim=(15,530),xticks=NS,xlabel="$n$",ylabel="Time (ms)",
            title=f"({letter}) {c.upper()} "+("first score" if key=="first_ms" else "total elapsed"))
        ax.tick_params(axis="x",labelsize=8)
        ax.grid(axis="y",which="major",alpha=.15,linewidth=.6);ax.set_axisbelow(True)
    handles=[Line2D([0],[0],color=col,lw=1.7,label=l) for col,l in zip(COLORS,LABELS)]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8)
    handles=[Line2D([0],[0],color="#444444",label=f"$M={M}$",lw=1.2,ms=5,
        markerfacecolor="none" if M==400 else "#444444",**STYLES[M]) for M in MS]
    handles += [Line2D([0],[0],color="#444444",marker=mk,linestyle="none",label=lab,ms=6) for mk,lab in (("*","Partial"),("x","Parity failed"))]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.935),ncol=4,frameon=False,fontsize=8)
    for ext in ("pdf","svg","png"):fig.savefig(OUT/f"timing_combined.{ext}",dpi=240)
    plt.close(fig)
def findings(rows):
    def count(M,m):
        return sum(r["status"]=="ok" for r in rows if int(r["M"])==M and r["method"]==m)
    def tm(M,c,m):
        g=group(rows,M,512,c,m);assert all(status(r)=="valid" for r in g)
        return elapsed(g)
    ratio=lambda M,c:tm(M,c,"Naive")/tm(M,c,"Right")
    growth=lambda c,m:tm(400,c,m)/tm(100,c,m)
    relaxed=[r for r in read("raw_timings.csv") if r["protocol"]=="relaxed"]
    rc=[sum(r["status"]=="ok" for r in relaxed if int(r["M"])==M) for M in MS]
    gram=[count(M,"Gram") for M in MS];band=[count(M,"Banded") for M in MS]
    assert all(count(M,m)==30 for M in MS for m in ("SVD","Right","Naive"))
    comparisons=read("grid_comparisons.csv")
    vals=[[statistics.median(float(r[k]) for r in comparisons if r["criterion"]==c) for k in ("abs_s_change","relative_fit_change")] for c in ("cv","gcv")]
    put("findings.tex",
        f"At $n=512$, right-only SVD is faster than explicit dense inversion by median elapsed-time ratios of {ratio(100,'cv'):.1f} and {ratio(100,'gcv'):.1f} for CV and GCV at $M=100$, increasing to {ratio(400,'cv'):.1f} and {ratio(400,'gcv'):.1f} at $M=400$. "
        f"Quadrupling the grid increases right-only elapsed time by factors of {growth('cv','Right'):.2f} and {growth('gcv','Right'):.2f}, versus {growth('cv','Naive'):.2f} and {growth('gcv','Naive'):.2f} for dense inversion. This is consistent with amortized spectral preparation.\n\n"
        f"Both SVD variants and dense inversion validate all 30 searches per grid. Gram validates {gram[0]}/30 and {gram[1]}/30, while Banded validates {band[0]}/30 and {band[1]}/30 at the strict cutoff (respectively $M=100,400$). The separate $10^{{-6}}$ cutoff yields {rc[0]}/30 and {rc[1]}/30 validated Banded searches. Across 15 paired series per criterion, median absolute smoothness changes are {vals[0][0]:.4f} (CV) and {vals[1][0]:.4f} (GCV); median relative fit changes are {vals[0][1]:.4f} and {vals[1][1]:.4f}.")
def main():
    rows,source=check()
    OUT.mkdir(exist_ok=True)
    table(rows);figure(rows);findings(rows)
    put("manifest.json",json.dumps(dict(source_experiment=source["experiment"],source_commit=source["source_commit"],
        raw_timings_sha256=source["hashes"]["raw_timings.csv"],render_only=True,matplotlib=matplotlib.__version__,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name!="manifest.json"}),indent=2))
    check()
    print("Combined figure and paired table regenerated; frozen experiment verified unchanged.")
if __name__=="__main__":main()
