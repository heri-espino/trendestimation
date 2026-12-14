"""Render frozen Experiment017 medians using shared linear axes."""
import csv, hashlib, json, statistics
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
HERE=Path(__file__).resolve().parent; OUT=HERE/"outputs"
NS=(32,64,128,256,512); MS=(100,400); CS=("cv","gcv","sure")
METHODS=("SVD","Right","Gram","Banded","Naive")
LABELS=("SVD","Right-only","Gram","Banded","Naive dense")
COLORS=("#0072B2","#009E73","#CC79A7","#D55E00","#555555")
MARKERS=("o","s","D","^","v")
def verify(folder):
    man=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,h in man["hashes"].items():
        data=(folder/name).read_bytes()
        assert h in (hashlib.sha256(data).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest()),name
def main():
    base=HERE.parent/"experiment017";verify(base/"outputs");verify(base/"presentation")
    records=json.loads((base/"presentation"/"plotted_values.json").read_text(encoding="utf-8"))
    with (base/"outputs"/"raw_timings.csv").open(newline="",encoding="utf-8") as f:
        rows=[r for r in csv.DictReader(f) if r["protocol"]=="strict"]
    assert len(rows)==450
    def status(r):
        return "partial" if not r["total_ms"] else "valid" if r["status"]=="ok" else "invalid"
    expected=[]
    for M in MS:
        for c in CS:
            for m in METHODS:
                for n in NS:
                    g=[r for r in rows if int(r["M"])==M and r["criterion"]==c and r["method"]==m and int(r["n"])==n]
                    assert len(g)==3
                    first=[float(r["first_ms"]) for r in g if r["first_ms"]]
                    if first:expected.append(dict(metric="first_ms",M=M,criterion=c,method=m,status="valid",n=n,value_ms=statistics.median(first)))
                    for flag in ("valid","partial","invalid"):
                        vals=[float(r["total_ms"] or r["elapsed_until_failure_ms"]) for r in g if status(r)==flag]
                        if vals:expected.append(dict(metric="elapsed",M=M,criterion=c,method=m,status=flag,n=n,value_ms=statistics.median(vals)))
    key=lambda r:tuple(r[k] for k in ("metric","M","criterion","method","n","status"))
    assert len(records)==len(expected)==300
    assert sorted(records,key=key)==sorted(expected,key=key)
    OUT.mkdir(exist_ok=False)
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"axes.linewidth":.65,"pdf.fonttype":42,"svg.fonttype":"none","xtick.major.size":3,"ytick.major.size":3})
    segments=[];scales={};overflow=[]
    for metric,name in (("first_ms","first_score"),("elapsed","total_elapsed")):
        vals=[r["value_ms"] for r in records if r["metric"]==metric]
        high=max(vals)*1.08
        ticks=MaxNLocator(nbins=4,steps=[1,2,2.5,5,10]).tick_values(0,high)
        high=float(ticks[-1])
        if metric=="elapsed":
            high=1000.;ticks=np.arange(0,1001,250)
        scales[metric]=dict(limits=[0,high],ticks=ticks.tolist(),yscale="linear",xscale="ordered sample sizes")
        fig,axes=plt.subplots(2,3,figsize=(7.15,3.6 if metric=="first_ms" else 3.8),sharex=True,sharey=True)
        fig.subplots_adjust(left=.125,right=.985,bottom=.13,top=.83 if metric=="first_ms" else .76,hspace=.19,wspace=.13)
        for i,M in enumerate(MS):
            for j,c in enumerate(CS):
                ax=axes[i,j]
                for m,col,mk in zip(METHODS,COLORS,MARKERS):
                    points=[r for r in records if r["metric"]==metric and r["M"]==M and r["criterion"]==c and r["method"]==m]
                    # The frozen dataset contains one median per sample-size cell.
                    assert len(points)==5 and len({r["n"] for r in points})==5
                    points.sort(key=lambda r:r["n"])
                    for k,(a,b) in enumerate(zip(points[:-1],points[1:])):
                        solid=a["status"]==b["status"]=="valid"
                        ax.plot([k,k+1],[a["value_ms"],b["value_ms"]],color=col,ls="-" if solid else "--",lw=1.2,alpha=.85,zorder=3)
                        segments.append(dict(metric=metric,M=M,criterion=c,method=m,n_from=a["n"],n_to=b["n"],status_from=a["status"],status_to=b["status"],style="solid" if solid else "dashed"))
                    for k,r in enumerate(points):
                        flag=r["status"]
                        if r["value_ms"]>high:
                            overflow.append(r)
                            # Mark the actual boundary crossing; separate the two labels.
                            prev=points[k-1]["value_ms"]
                            cross=k-1+(high-prev)/(r["value_ms"]-prev)
                            ax.annotate("",xy=(cross,high*.995),
                                xytext=(cross-.025,high*.95),
                                arrowprops=dict(arrowstyle="-|>",color=col,lw=1.1),annotation_clip=False)
                            label_y=.95 if m=="Banded" else .84
                            ax.text(.045,label_y,f'{m}: {r["value_ms"]:.0f} ms',
                                transform=ax.transAxes,ha="left",va="top",fontsize=7,color=col,
                                bbox=dict(facecolor="white",edgecolor="none",pad=.8))
                        else:
                            ax.plot(k,r["value_ms"],color=col,marker=mk if flag=="valid" else "*" if flag=="partial" else "x",ls="none",ms=3.7 if flag=="valid" else 5.3,markeredgewidth=.8 if flag=="valid" else 1.0,zorder=5)
                ax.set(yscale="linear",ylim=(0,high),yticks=ticks,xlim=(-.15,4.15),xticks=range(5),xticklabels=[str(n) for n in NS])
                ax.spines["bottom"].set_visible(i==1);ax.spines["left"].set_visible(j==0)
                ax.tick_params(axis="x",bottom=i==1,labelbottom=i==1,labelrotation=0,labelsize=8)
                ax.tick_params(axis="y",left=j==0,labelleft=j==0,labelsize=8)
                if i==0:ax.set_title(c.upper(),fontsize=10,pad=6)
                if j==0:ax.set_ylabel(f"$M={M}$\nTime (ms)",labelpad=6)
                if i==1:ax.set_xlabel("$n$",labelpad=2)
                ax.grid(axis="y",alpha=.15,lw=.55);ax.set_axisbelow(True)
                assert ax.get_yscale()=="linear" and ax.spines["bottom"].get_visible()==(i==1) and ax.spines["left"].get_visible()==(j==0)
        handles=[Line2D([0],[0],color=col,lw=1.2,marker=mk,ms=3.7,label=l) for col,mk,l in zip(COLORS,MARKERS,LABELS)]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.7)
        if metric=="elapsed":
            fig.legend(handles=[Line2D([0],[0],color="#444444",marker=mk,ls="--",label=l,ms=5.3) for mk,l in (("*","Partial"),("x","Parity failed"))],loc="upper center",bbox_to_anchor=(.5,.93),ncol=2,frameon=False,fontsize=8)
        for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=300)
        plt.close(fig)
    assert len(segments)==240
    assert len(overflow)==6 and all(r["metric"]=="elapsed" and r["status"]=="invalid" for r in overflow)
    (OUT/"overflow.json").write_text(json.dumps(overflow,indent=2)+"\n",encoding="utf-8")
    (OUT/"plotted_values.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    (OUT/"segments.json").write_text(json.dumps(segments,indent=2)+"\n",encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment024",overflow_points=len(overflow),render_only=True,source="Experiment017",records=300,segments=240,dashed_segments=sum(r["style"]=="dashed" for r in segments),axes=scales,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}),indent=2)+"\n",encoding="utf-8")
    print("300 original medians verified, 240 segments, shared linear y scales.",flush=True)
if __name__=="__main__":main()
