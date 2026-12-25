"""Produce separate bold-winner tables and a clean SURE dashboard."""
import csv, hashlib, json, math, statistics, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"experiment014"))
from render_compact import check, group, med, elapsed, status, NS, MS, METHODS, LABELS, COLORS
from render_small_multiples import values, MARKERS, FLAGS
OUT=HERE/"presentation"
def put(name,s):(OUT/name).write_text(s.rstrip()+"\n",encoding="utf-8")
def valid(g):return all(status(r)=="valid" for r in g)
def first(g):return med(g,"first_ms") if all(r["first_ms"] for r in g) else math.inf
def bold(s,yes):return r"\textbf{"+s+"}" if yes else s
def table(rows,c):
    lines=[r"\begin{table*}[pos=!tbp]",r"\centering\footnotesize",r"\setlength{\tabcolsep}{2.5pt}",
        r"\caption{"+c.upper()+r" median total elapsed time and first-score latency (parentheses), in ms, for $M=100$ and $M=400$. Bold indicates the fastest eligible median in each workload and metric.}",
        r"\label{tab:timing-"+c+"}",r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}r"+"rr"*5+r"@{}}",
        r"\toprule",r"$n$ & "+" & ".join(r"\multicolumn{2}{c}{"+l+"}" for l in LABELS)+r"\\",
        " ".join(r"\cmidrule(lr){"+f"{2+2*i}-{3+2*i}"+"}" for i in range(5)),
        r" & "+" & ".join(str(M) for _ in METHODS for M in MS)+r"\\",r"\midrule"]
    winners=[]
    for n in NS:
        cells={}
        for M in MS:
            groups={m:group(rows,M,n,c,m) for m in METHODS}
            total=min(elapsed(g) for g in groups.values() if valid(g))
            latency=min(first(g) for g in groups.values())
            for m,g in groups.items():
                parts=[]
                for flag,symbol in (("valid",""),("partial",r"$^{*}$"),("invalid",r"$^{\dagger}$")):
                    sub=[r for r in g if status(r)==flag]
                    if not sub:continue
                    count="" if len(sub)==3 else f" [{len(sub)}/3]"
                    t=elapsed(sub);f=med(sub,"first_ms")
                    wt=flag=="valid" and len(sub)==3 and t==total
                    wf=len(sub)==3 and math.isfinite(f) and f==latency
                    parts.extend([bold(f"{t:.2f}",wt)+symbol+count,bold(f"({f:.2f})",wf) if math.isfinite(f) else "(--)"])
                    if wt or wf:winners.append(dict(criterion=c,n=n,M=M,method=m,total_winner=wt,first_winner=wf))
                cells[m,M]=r"\shortstack[r]{"+r"\\".join(parts)+"}"
        lines.append(" & ".join([str(n)]+[cells[m,M] for m in METHODS for M in MS])+r"\\")
    lines += [r"\bottomrule",r"\end{tabular*}",r"\par\smallskip",
        r"\begin{minipage}{.98\textwidth}\footnotesize",
        r"$^{*}$ Partial; $^{\dagger}$ parity failed. Total-time winners require three validated searches; latency winners require three recorded first scores, even if later candidates fail. Status groups are not pooled. Shared inverse-map costs excluded.",
        r"\end{minipage}",r"\end{table*}"]
    put("timing_"+c+".tex","\n".join(lines))
    return winners

def figure(rows):
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.7,"pdf.fonttype":42,"svg.fonttype":"none"})
    fig,axes=plt.subplots(2,2,figsize=(7.15,3.85))
    fig.subplots_adjust(left=.10,right=.985,bottom=.105,top=.83,hspace=.44,wspace=.16)
    # Same scales for both workloads and all criteria, expanding only if SURE requires it.
    settings={}
    for key in ("first_ms","elapsed"):
        ar=np.concatenate([values(rows,M,c,key,m,f) for M in MS for c in ("cv","gcv","sure") for m in METHODS for f in FLAGS])
        ar=ar[np.isfinite(ar)&(ar>0)];lo,hi=np.log2(ar.min()),np.log2(ar.max())
        step=max(1,math.ceil((hi-lo)/6));ticks=2.**np.arange(math.ceil(lo/step)*step,math.floor(hi/step)*step+1,step)
        settings[key]=(2**(lo-.25),2**(hi+.25),ticks)
    for i,(ax,(M,key)) in enumerate(zip(axes.flat,[(M,k) for k in ("first_ms","elapsed") for M in MS])):
        for m,col,mk in zip(METHODS,COLORS,MARKERS):
            for flag in FLAGS:
                y=values(rows,M,"sure",key,m,flag)
                if not np.isfinite(y).any():continue
                ax.plot(NS,y,color=col,marker=mk if flag=="valid" else ("*" if flag=="partial" else "x"),
                    ls="-" if flag=="valid" else "none",lw=1.35,ms=3.7 if flag=="valid" else 6,
                    alpha=.87 if flag=="valid" else 1.,zorder=3 if flag=="valid" else 8)
        lo,hi,ticks=settings[key]
        ax.set_yscale("log",base=2);ax.set_ylim(lo,hi)
        ax.yaxis.set_major_locator(FixedLocator(ticks));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f"{v:g}"))
        ax.yaxis.set_minor_locator(NullLocator())
        ax.set(xlim=(15,530),xticks=NS,title=f"({chr(97+i)}) $M={M}$ "+("first score" if key=="first_ms" else "total elapsed"))
        if i%2==0:ax.set_ylabel("Time (ms)")
        else:ax.tick_params(axis="y",labelleft=False)
        if i>=2:ax.set_xlabel("$n$")
        ax.tick_params(axis="both",labelsize=8);ax.grid(axis="y",which="major",alpha=.11,linewidth=.55);ax.set_axisbelow(True)
    handles=[Line2D([0],[0],color=col,lw=1.35,marker=mk,ms=3.7,alpha=.87,label=l) for col,mk,l in zip(COLORS,MARKERS,LABELS)]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8)
    fig.legend(handles=[Line2D([0],[0],color="#444444",marker=mk,ls="none",label=l,ms=5.5) for mk,l in (("*","Partial"),("x","Parity failed"))],
        loc="upper center",bbox_to_anchor=(.5,.935),ncol=2,frameon=False,fontsize=8)
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"timing_sure.{ext}",dpi=240)
    plt.close(fig)
def main():
    rows,source=check()
    with (HERE/"outputs"/"raw_timings.csv").open(newline="") as f:all_sure=list(csv.DictReader(f))
    sure=[r for r in all_sure if r["protocol"]=="strict"];assert len(sure)==150
    rows+=sure;OUT.mkdir(exist_ok=True)
    wins=[]
    for c in ("cv","gcv","sure"):wins.extend(table(rows,c))
    put("winners.json",json.dumps(wins,indent=2));figure(rows)
    parts=[]
    for M in MS:
        counts=[sum(r["status"]=="ok" for r in sure if int(r["M"])==M and r["method"]==m) for m in METHODS]
        rc=sum(r["status"]=="ok" for r in all_sure if int(r["M"])==M and r["protocol"]=="relaxed")
        parts.append(f"For $M={M}$, SURE validates "+", ".join(f"{l} {v}/15" for l,v in zip(LABELS,counts))+f"; the relaxed Banded cutoff validates {rc}/15.")
        a=group(rows,M,512,"sure","Right");z=group(rows,M,512,"sure","Naive")
        if valid(a) and valid(z):parts.append(f"At $n=512$, the dense/right-only median elapsed-time ratio for SURE is {elapsed(z)/elapsed(a):.1f}.")
    put("findings.tex"," ".join(parts))
    put("manifest.json",json.dumps(dict(input_experiment014=source["hashes"]["raw_timings.csv"],
        input_experiment015=hashlib.sha256((HERE/"outputs"/"raw_timings.csv").read_bytes()).hexdigest(),
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name!="manifest.json"}),indent=2))
    check()
if __name__=="__main__":main()
