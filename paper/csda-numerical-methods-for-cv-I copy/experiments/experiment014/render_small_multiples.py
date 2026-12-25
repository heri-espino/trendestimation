"""Render-only small multiples for Experiment014; preserve all prior artifacts."""
import hashlib, json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
from render_compact import (check, group, med, elapsed, status, NS, MS, METHODS, LABELS, COLORS)

HERE=Path(__file__).resolve().parent
OUT=HERE/"presentation_small_multiples"
MARKERS=("o","s","D","^","v")
CRITERIA=("cv","gcv")
FLAGS=("valid","partial","invalid")

def values(rows,M,c,key,m,flag):
    out=[]
    for n in NS:
        g=group(rows,M,n,c,m)
        if key=="first_ms":
            val=med(g,key) if flag=="valid" else np.nan
        else:
            sub=[r for r in g if status(r)==flag]
            val=elapsed(sub) if sub else np.nan
        out.append(val)
    return np.asarray(out)

def main():
    rows,source=check()
    prior=HERE/"presentation"
    prev=json.loads((prior/"manifest.json").read_text(encoding="utf-8"))
    assert prev["raw_timings_sha256"]==source["hashes"]["raw_timings.csv"]
    for name,digest in prev["hashes"].items():
        data=(prior/name).read_bytes()
        assert digest in (hashlib.sha256(data).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest()),name
    OUT.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.7,
        "pdf.fonttype":42,"svg.fonttype":"none","xtick.major.size":3,"ytick.major.size":3})
    scales={}
    for key in ("first_ms","elapsed"):
        arr=np.concatenate([values(rows,M,c,key,m,f) for M in MS for c in CRITERIA for m in METHODS for f in FLAGS])
        arr=arr[np.isfinite(arr)&(arr>0)]
        lo,hi=np.log2(arr.min()),np.log2(arr.max())
        step=max(1,math.ceil((hi-lo)/6))
        ticks=2.**np.arange(math.ceil(lo/step)*step,math.floor(hi/step)*step+1,step)
        scales[key]=(2**(lo-.25),2**(hi+.25),ticks)
    records=[]
    for M in MS:
        fig,axes=plt.subplots(2,2,figsize=(7.15,3.85))
        fig.subplots_adjust(left=.10,right=.985,bottom=.105,top=.83,hspace=.44,wspace=.16)
        for i,(ax,(c,key)) in enumerate(zip(axes.flat,[(c,k) for k in ("first_ms","elapsed") for c in CRITERIA])):
            for m,color,marker in zip(METHODS,COLORS,MARKERS):
                for flag in FLAGS:
                    y=values(rows,M,c,key,m,flag)
                    if not np.isfinite(y).any():continue
                    # No connections across validation states. Invalid or partial
                    # points get a single status glyph, not two superposed markers.
                    if flag=="valid":
                        ax.plot(NS,y,color=color,marker=marker,linestyle="-",lw=1.35,ms=3.7,
                                alpha=.87,markeredgewidth=.55)
                    else:
                        ax.plot(NS,y,color=color,linestyle="none",marker="*" if flag=="partial" else "x",
                                ms=6,alpha=1.,markeredgewidth=1.1,zorder=8)
                    for n,val in zip(NS,y):
                        if np.isfinite(val):records.append(dict(M=M,criterion=c,metric=key,method=m,status=flag,n=n,value=float(val)))
            lo,hi,ticks=scales[key]
            ax.set_yscale("log",base=2);ax.set_ylim(lo,hi)
            ax.yaxis.set_major_locator(FixedLocator(ticks))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda v,pos:f"{v:g}"))
            ax.yaxis.set_minor_locator(NullLocator())
            ax.set(xlim=(15,530),xticks=NS,
                title=f"({chr(97+i)}) {c.upper()} "+("first score" if key=="first_ms" else "total elapsed"))
            if i%2==0:ax.set_ylabel("Time (ms)")
            else:ax.tick_params(axis="y",labelleft=False)
            if i>=2:ax.set_xlabel("$n$")
            ax.tick_params(axis="both",labelsize=8)
            ax.grid(axis="y",which="major",alpha=.11,linewidth=.55)
            ax.set_axisbelow(True)
        handles=[Line2D([0],[0],color=col,lw=1.35,marker=mk,ms=3.7,alpha=.87,label=l)
                 for col,mk,l in zip(COLORS,MARKERS,LABELS)]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,
                   columnspacing=1.4,handlelength=1.7)
        handles=[Line2D([0],[0],color="#444444",marker=mk,linestyle="none",label=lab,ms=5.5)
                 for mk,lab in (("*","Partial"),("x","Parity failed"))]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.935),ncol=2,frameon=False,fontsize=8)
        for ext in ("pdf","png","svg"):fig.savefig(OUT/f"timing_{M}_clean.{ext}",dpi=240)
        plt.close(fig)
    # Each strict cell appears once in first-score and once in total-time records.
    assert len(records)==200, len(records)
    (OUT/"plotted_values.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    manifest=dict(source_experiment="Experiment014",render_only=True,source_commit=source["source_commit"],
        raw_timings_sha256=source["hashes"]["raw_timings.csv"],matplotlib=matplotlib.__version__,
        axes={key:dict(limits=[lo,hi],ticks=ticks.tolist()) for key,(lo,hi,ticks) in scales.items()},
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name!="manifest.json"})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    check()
    print("Rendered both small multiples; 200 plotted medians, frozen data and prior presentation verified.")
if __name__=="__main__":main()
