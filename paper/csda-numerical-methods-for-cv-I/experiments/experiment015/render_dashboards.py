"""Publication-only 2x3 dashboards; all numerical inputs and earlier plots stay frozen."""
import csv, hashlib, json, math, sys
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

OUT=HERE/"presentation_dashboards"
CRITERIA=("cv","gcv","sure")

def verify_manifest(folder):
    man=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,digest in man["hashes"].items():
        data=(folder/name).read_bytes()
        assert digest in (hashlib.sha256(data).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest()),name
    return man

def main():
    rows,cv_source=check()
    sure_source=verify_manifest(HERE/"outputs")
    presentation=verify_manifest(HERE/"presentation")
    assert presentation["input_experiment014"]==cv_source["hashes"]["raw_timings.csv"]
    raw=(HERE/"outputs"/"raw_timings.csv").read_bytes()
    assert presentation["input_experiment015"] in (hashlib.sha256(raw).hexdigest(),hashlib.sha256(raw.replace(b"\r\n",b"\n")).hexdigest())
    with (HERE/"outputs"/"raw_timings.csv").open(newline="",encoding="utf-8") as f:all_sure=list(csv.DictReader(f))
    assert len(all_sure)==180
    rows += [r for r in all_sure if r["protocol"]=="strict"]
    assert len(rows)==450
    # Verify independent winners for each of 30 criterion/sample-size/grid cells.
    winners=json.loads((HERE/"presentation"/"winners.json").read_text(encoding="utf-8"))
    for c in CRITERIA:
        table=(HERE/"presentation"/f"timing_{c}.tex").read_text(encoding="utf-8")
        assert table.count(r"\textbf{")==20, c
        for n in NS:
            for M in MS:
                groups={m:group(rows,M,n,c,m) for m in METHODS}
                totals={m:elapsed(g) for m,g in groups.items() if all(status(r)=="valid" for r in g)}
                firsts={m:med(g,"first_ms") for m,g in groups.items() if all(r["first_ms"] for r in g)}
                for flag,metric in (("total_winner",totals),("first_winner",firsts)):
                    expected={m for m,t in metric.items() if t==min(metric.values())}
                    observed={r["method"] for r in winners if r["criterion"]==c and r["n"]==n and r["M"]==M and r[flag]}
                    assert expected==observed,(c,n,M,flag,expected,observed)
    OUT.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,
        "axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.65,
        "pdf.fonttype":42,"svg.fonttype":"none","xtick.major.size":3,"ytick.major.size":3})
    records=[];scales={}
    for key,name in (("first_ms","first_score"),("elapsed","total_elapsed")):
        arr=np.concatenate([values(rows,M,c,key,m,f) for M in MS for c in CRITERIA for m in METHODS for f in FLAGS])
        arr=arr[np.isfinite(arr)&(arr>0)]
        lo,hi=np.log2(arr.min()),np.log2(arr.max())
        step=max(1,math.ceil((hi-lo)/5))
        ticks=2.**np.arange(math.ceil(lo/step)*step,math.floor(hi/step)*step+1,step)
        low,high=2**(lo-.25),2**(hi+.25)
        scales[key]=dict(limits=[low,high],ticks=ticks.tolist())
        fig,axes=plt.subplots(2,3,figsize=(7.15,3.45 if key=="first_ms" else 3.65),sharex=True,sharey=True)
        fig.subplots_adjust(left=.125,right=.985,bottom=.12,top=.82 if key=="first_ms" else .76,hspace=.24,wspace=.20)
        for i,M in enumerate(MS):
            for j,c in enumerate(CRITERIA):
                ax=axes[i,j]
                for m,col,mk in zip(METHODS,COLORS,MARKERS):
                    for flag in FLAGS:
                        y=values(rows,M,c,key,m,flag)
                        if not np.isfinite(y).any():continue
                        ax.plot(NS,y,color=col,marker=mk if flag=="valid" else ("*" if flag=="partial" else "x"),
                            ls="-" if flag=="valid" else "none",lw=1.15,ms=3.0 if flag=="valid" else 5.3,
                            alpha=.78 if flag=="valid" else 1.,markeredgewidth=.7 if flag=="valid" else 1.0,
                            zorder=3 if flag=="valid" else 8)
                        for n,val in zip(NS,y):
                            if np.isfinite(val):records.append(dict(metric=key,M=M,criterion=c,method=m,status=flag,n=n,value_ms=float(val)))
                ax.set_yscale("log",base=2);ax.set_ylim(low,high)
                ax.yaxis.set_major_locator(FixedLocator(ticks))
                ax.yaxis.set_major_formatter(FuncFormatter(lambda val,pos:f"{val:g}"))
                ax.yaxis.set_minor_locator(NullLocator())
                ax.set(xlim=(12,532),xticks=NS)
                if i==0:ax.set_title(c.upper(),fontsize=10,pad=5)
                if j==0:ax.set_ylabel(f"$M={M}$\nTime (ms)",labelpad=5)
                if i==1:
                    ax.set_xlabel("$n$",labelpad=1)
                    ax.tick_params(axis="x",labelrotation=35)
                ax.tick_params(axis="both",labelsize=7.8)
                ax.grid(axis="y",which="major",alpha=.11,linewidth=.5)
                ax.set_axisbelow(True)
        handles=[Line2D([0],[0],color=col,lw=1.25,marker=mk,ms=3.4,alpha=.78,label=l) for col,mk,l in zip(COLORS,MARKERS,LABELS)]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.6)
        if key=="elapsed":
            fig.legend(handles=[Line2D([0],[0],color="#444444",marker=mk,ls="none",label=l,ms=5.5)
                for mk,l in (("*","Partial"),("x","Parity failed"))],loc="upper center",bbox_to_anchor=(.5,.93),ncol=2,frameon=False,fontsize=8)
        for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=300)
        plt.close(fig)
    assert len(records)==300,len(records)
    assert len({(r["metric"],r["M"],r["criterion"],r["method"],r["status"],r["n"]) for r in records})==300
    (OUT/"plotted_values.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    manifest=dict(render_only=True,source_experiment014=cv_source["hashes"]["raw_timings.csv"],
        source_experiment015=sure_source["hashes"]["raw_timings.csv"],table_winners_verified=60,
        matplotlib=matplotlib.__version__,axes=scales,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name!="manifest.json"})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    check();verify_manifest(HERE/"outputs");verify_manifest(HERE/"presentation")
    print("300 plotted medians and 60 independent table winners verified; numerical archives unchanged.",flush=True)

if __name__=="__main__":main()
