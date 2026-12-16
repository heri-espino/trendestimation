"""Zoom the total-time dashboard using only the four non-Naive median maxima.
No timing or fitting is performed. All other Experiment031 figures remain frozen.
"""
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
HERE=Path(__file__).resolve().parent;OUT=HERE/"outputs"
spec=importlib.util.spec_from_file_location("previous_style",HERE.parent/"experiment031"/"render.py")
prev=importlib.util.module_from_spec(spec);spec.loader.exec_module(prev)
def main():
    OUT.mkdir(exist_ok=False)
    source=HERE.parent/"experiment031"/"outputs"
    original=prev.verify(source)
    palette=prev.configure_palette()
    assert palette==original["palette"],"Palette changed"
    prev.OUT=OUT
    points=[r for r in json.loads((source/"plotted_values.json").read_text(encoding="utf-8")) if r["figure"]=="total_elapsed"]
    assert len(points)==210
    ix={(r["n"],r["M"],r["criterion"],r["method"]):r for r in points}
    ns,ms,cs=prev.NS,prev.MS,prev.CS
    maximum=max(r["value_ms"] for r in points if r["method"]!="Naive" and r["value_ms"] is not None)
    # Shared nice ceiling: a multiple of 2500 ms, with at least 5% headroom.
    step=2500.;high=float(np.ceil(1.05*maximum/step)*step)
    assert high==7500. and maximum<high
    low=0.;ticks=np.arange(low,high+1,step)
    yview=(-.055*high,1.015*high)
    clipped=[];geometry=[]
    fig,axes=plt.subplots(2,3,figsize=(7.15,3.85),sharex=True,sharey=True)
    fig.subplots_adjust(left=.16,right=.98,bottom=.17,top=.83,hspace=.35,wspace=.30)
    for i,M in enumerate(ms):
        for j,c in enumerate(cs):
            ax=axes[i,j];xt=np.arange(len(ns))
            ax.set_xticks(xt,labels=[str(n) for n in ns]);ax.set_yticks(ticks)
            ax.set_xlim(-.35,len(ns)-1+.35);ax.set_ylim(*yview)
            for method,col,mk,alpha in zip(prev.METHODS,prev.COLORS,prev.MARKERS,prev.ALPHAS):
                rr=[ix[n,M,c,method] for n in ns]
                v=np.array([r["value_ms"] if r["value_ms"] is not None else np.nan for r in rr])
                line,=ax.plot(xt,v,color=col,lw=1.2,alpha=alpha,marker="None",linestyle="-")
                np.testing.assert_array_equal(line.get_ydata(),v)
                if method=="Naive":
                    # Clip the actual line at the displayed ceiling, not the padded viewport.
                    # This preserves the true slope and crossing position.
                    clip=Rectangle((-.35,yview[0]),len(ns)-1+.70,high-yview[0],transform=ax.transData)
                    line.set_clip_on(True);line.set_clip_path(clip)
                for k,(row,y) in enumerate(zip(rr,v)):
                    if not np.isfinite(y):continue
                    if y>high:
                        assert method=="Naive"
                        clipped.append(row.copy());continue
                    marker,=ax.plot(k,y,color=col,marker=mk,ls="none",ms=4.2,
                        markerfacecolor=col if row["count"]==31 else "white",
                        markeredgewidth=.65,alpha=alpha,zorder=5,clip_on=False)
                    assert not marker.get_clip_on()
            prev.style_axes(ax,xbounds=(0,len(ns)-1),ybounds=(low,high))
            ax.tick_params(axis="x",bottom=True,labelbottom=i==1,labelsize=7,rotation=0)
            ax.tick_params(axis="y",left=True,labelleft=j==0,labelsize=8)
            if i==0:ax.set_title(c.upper(),fontsize=10,pad=6)
            if j==0:ax.set_ylabel(f"$M={M}$\nTime (ms)",labelpad=6)
            if i==1:ax.set_xlabel("$n$",labelpad=2)
            geometry.append(dict(M=M,criterion=c,viewport_x=list(ax.get_xlim()),viewport_y=list(ax.get_ylim()),
                x_spine=list(ax.spines["bottom"].get_bounds()),y_spine=list(ax.spines["left"].get_bounds())))
    handles=[Line2D([0],[0],color=col,alpha=alpha,lw=1.2,marker=mk,ms=4.2,label=lab)
        for col,mk,lab,alpha in zip(prev.COLORS,prev.MARKERS,prev.LABELS,prev.ALPHAS)]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.7)
    prev.save(fig,"total_elapsed_zoom")
    assert len(geometry)==6 and clipped and all(r["method"]=="Naive" for r in clipped)
    (OUT/"plotted_values.json").write_text(json.dumps(points,indent=2)+"\n",encoding="utf-8")
    (OUT/"clipped_points.json").write_text(json.dumps(clipped,indent=2)+"\n",encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment032",source="Experiment031",
        source_figure="total_elapsed",points=len(points),maximum_non_naive_ms=maximum,
        limits=[low,high],ticks=ticks.tolist(),clipped_naive_points=len(clipped),geometry=geometry,palette=palette,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}),indent=2)+"\n",encoding="utf-8")
    print(f"All 210 original total-time medians preserved. Non-Naive maximum={maximum:.6f} ms; ceiling={high:.0f} ms; {len(clipped)} Naive markers outside display.")
if __name__=="__main__":main()
