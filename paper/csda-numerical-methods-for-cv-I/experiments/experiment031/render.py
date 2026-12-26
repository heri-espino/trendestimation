"""Publication-only detached axes; no timed workload or parameter selection."""
import csv,hashlib,json,importlib.util,importlib.metadata
from pathlib import Path
import numpy as np
from scipy.linalg import svd
from scipy.special import expit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator
from matplotlib import font_manager
import awesomefigures as cc
HERE=Path(__file__).resolve().parent;OUT=HERE/"outputs"
NS=(32,64,128,256,512,1024,2048);MS=(100,400);CS=("cv","gcv","sure")
METHODS=("SVD","Right","Gram","Banded","Naive")
LABELS=("SVD","Right-only","Gram","Banded","Naive dense")
HUES=(70,160,250,340)
MARKERS=("o","s","^","D","v")
COLORS=()
ALPHAS=()
def configure_palette():
    global COLORS,ALPHAS
    cc.set_style("heri",font="STIXGeneral",rasterize=True,use_tex=False)
    # Retain explicit data markers; avoid the style cycle adding markers to connecting lines.
    plt.rcParams.update({"axes.prop_cycle":matplotlib.cycler(color=plt.rcParams["axes.prop_cycle"].by_key()["color"]),
        "axes.grid":False,"font.size":9,"savefig.bbox":None,"mathtext.fontset":"stix","font.family":"STIXGeneral","pdf.fonttype":42,"ps.fonttype":42})
    cc.register_palette("paper_palette",hues=list(HUES),ratio=1.4,start_luminance=.48,
        chroma=.23,markers=list(MARKERS[:4]),linestyles=["-"]*4,overwrite=True)
    scheme=list(cc.plot_scheme("paper_palette",alpha=.8,background="#ffffff",preserve_apparent=True))
    assert len(scheme)==4
    COLORS=tuple(s["color"] if "color" in s else s["c"] for s in scheme)+("#555555",)
    ALPHAS=tuple(s.get("alpha",None) for s in scheme)+(.8,)
    assert tuple(s.get("marker",m) for s,m in zip(scheme,MARKERS))==MARKERS[:4]
    font_manager.findfont(font_manager.FontProperties(family="STIXGeneral"),fallback_to_default=False)
    try:version=importlib.metadata.version("awesomefigures")
    except importlib.metadata.PackageNotFoundError:version=getattr(cc,"__version__","unpackaged")
    return {"package":"awesomefigures","version":str(version),"source_repository":"https://github.com/awesomefigures/awesomefigures","source_commit":"a9760351c1f72ccf7a1a2ef2ff14136d6e280d88","font":"STIXGeneral","hues":list(HUES),"ratio":1.4,
            "start_luminance":.48,"chroma":.23,"alpha":.8,"background":"#ffffff",
            "preserve_apparent":True,"styles":[dict(method=m,color=matplotlib.colors.to_hex(c,keep_alpha=True),alpha=a,marker=k) for m,c,a,k in zip(METHODS,COLORS,ALPHAS,MARKERS)]}
def read(p):
    with p.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def verify(folder):
    man=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,h in man["hashes"].items():
        data=(folder/name).read_bytes()
        candidates=[hashlib.sha256(data).hexdigest()]
        if name.endswith((".csv",".tex",".json",".svg")):
            candidates.extend(hashlib.sha256(b).hexdigest() for b in (data.replace(b"\r\n",b"\n"),data.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")))
        assert h in candidates,name
    return man
def style_axes(ax,offset=5,xbounds=None,ybounds=None):
    # Spine extents are independent of the padded plotting viewport.
    limits=(ax.get_xlim(),ax.get_ylim())
    def major_bounds(ticks,lim):
        t=[float(v) for v in ticks if min(lim)<=v<=max(lim)]
        return (min(t),max(t)) if len(t)>=2 else lim
    if xbounds is None:xbounds=major_bounds(ax.get_xticks(),limits[0])
    if ybounds is None:ybounds=major_bounds(ax.get_yticks(),limits[1])
    for side in ("top","right"):ax.spines[side].set_visible(False)
    for side,bounds in zip(("bottom","left"),(xbounds,ybounds)):
        spine=ax.spines[side];spine.set_visible(True);spine.set_position(("outward",offset))
        spine.set_bounds(*bounds);spine.set_color("black");spine.set_linewidth(.8)
        assert tuple(spine.get_bounds())==tuple(bounds)
    ax.tick_params(axis="both",which="major",direction="out",length=3.5,width=.8,pad=3,labelsize=9)
    ax.xaxis.set_minor_locator(NullLocator());ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(False);ax.xaxis.labelpad=5;ax.yaxis.labelpad=5
    assert (ax.get_xlim(),ax.get_ylim())==limits
    return ax
def save(fig,name):
    # The requested style rasterizes plotted artists; use 600 dpi for all exports.
    cc.save_figure(fig,str(OUT/f"{name}.pdf"),dpi=600,bbox_inches=None)
    for ext in ("png","svg"):fig.savefig(OUT/f"{name}.{ext}",dpi=600)
    plt.close(fig)
def timing():
    folder=HERE.parent/"experiment027"/"presentation";man=verify(folder)
    rows=read(folder/"cell_summary.csv")
    def convert(row):
        for k in ("n","M"):row[k]=int(row[k])
        for metric in ("first_ms","total_ms"):
            row[metric+"_median"]=float(row[metric+"_median"]) if row[metric+"_median"] else None
            row[metric+"_count"]=int(row[metric+"_count"])
        return row
    summary=[convert(r) for r in rows]
    ix={(r["n"],r["M"],r["criterion"],r["method"]):r for r in summary}
    assert len(ix)==210
    for c in CS:
        original=(folder/f"timing_{c}.tex").read_text(encoding="utf-8")
        result=original.replace(r"{table*}",r"{table}").replace(r"\begin{tabular*}{\textwidth}","\\resizebox{\\linewidth}{!}{%\n\\begin{tabular*}{\\textwidth}").replace(r"\end{tabular*}",r"\end{tabular*}}")
        assert result.replace(r"{table}",r"{table*}").replace("\\resizebox{\\linewidth}{!}{%\n","").replace(r"\end{tabular*}}",r"\end{tabular*}")==original
        (OUT/f"timing_{c}.tex").write_text(result,encoding="utf-8")
    points=[];scales={};geometry=[]
    # Preserve linear full-range main figures; also archive log-scale views for visibility at small n.
    for metric,name,log in (("first_ms","first_score",False),("total_ms","total_elapsed",False),
                             ("first_ms","first_score_log",True),("total_ms","total_elapsed_log",True)):
        sc=man["scales"][name];low,high=sc["limits"];ticks=sc["ticks"];scales[name]=sc
        fig,axes=plt.subplots(2,3,figsize=(7.15,3.85),sharex=True,sharey=True)
        fig.subplots_adjust(left=.16,right=.98,bottom=.17,top=.83,hspace=.35,wspace=.30)
        for i,M in enumerate(MS):
            for j,c in enumerate(CS):
                ax=axes[i,j]
                for m,col,mk,alpha in zip(METHODS,COLORS,MARKERS,ALPHAS):
                    rr=[ix[n,M,c,m] for n in NS];v=np.array([r[metric+"_median"] if r[metric+"_median"] is not None else np.nan for r in rr])
                    ax.plot(range(len(NS)),v,color=col,lw=1.2,alpha=alpha,marker="None",linestyle="-")
                    for k,(row,y) in enumerate(zip(rr,v)):
                        points.append(dict(figure=name,metric=metric,n=NS[k],M=M,criterion=c,method=m,value_ms=None if np.isnan(y) else float(y),count=row[metric+"_count"]))
                        if np.isfinite(y):ax.plot(k,y,color=col,marker=mk,ls="none",ms=4.2,
                            markerfacecolor=col if row[metric+"_count"]==31 else "white",markeredgewidth=.65,alpha=alpha,zorder=5,clip_on=False)
                if log:ax.set_yscale("log")
                else:
                    ax.set_yticks(ticks)
                    ax.ticklabel_format(axis="y",style="sci",scilimits=(-2,4))
                # Padding is display-only: preserve original scale and labeled ticks.
                xt=np.arange(len(NS))
                yview=(low/1.18,high*1.04) if log else (low-.055*(high-low),high+.015*(high-low))
                ax.set_xticks(xt,labels=[str(n) for n in NS])
                ax.set_xlim(-.35,len(NS)-1+.35);ax.set_ylim(*yview)
                style_axes(ax,xbounds=(0,len(NS)-1),ybounds=(low,high))
                geometry.append(dict(figure=name,M=M,criterion=c,viewport_x=list(ax.get_xlim()),viewport_y=list(ax.get_ylim()),
                    x_spine=list(ax.spines["bottom"].get_bounds()),y_spine=list(ax.spines["left"].get_bounds())))
                assert all(not line.get_clip_on() for line in ax.lines if line.get_marker() not in ("None","none","",None))
                ax.tick_params(axis="x",bottom=True,labelbottom=i==1,labelsize=7,rotation=0)
                ax.tick_params(axis="y",left=True,labelleft=j==0,labelsize=8)
                if i==0:ax.set_title(c.upper(),fontsize=10,pad=6)
                if j==0:ax.set_ylabel(f"$M={M}$\nTime (ms)",labelpad=6)
                if i==1:ax.set_xlabel("$n$",labelpad=2)
        handles=[Line2D([0],[0],color=col,alpha=alpha,lw=1.2,marker=mk,ms=4.2,label=l) for col,mk,l,alpha in zip(COLORS,MARKERS,LABELS,ALPHAS)]
        fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.7)
        save(fig,name)
    assert len(points)==840
    assert points==json.loads((folder/"plotted_values.json").read_text(encoding="utf-8"))
    assert scales==man["scales"]
    (OUT/"plotted_values.json").write_text(json.dumps(points,indent=2)+"\n",encoding="utf-8")
    assert len(geometry)==24
    (OUT/"axes_geometry.json").write_text(json.dumps(geometry,indent=2)+"\n",encoding="utf-8")
    return scales
def beta_figure():
    # Reconstruct only the existing illustration's fixed curve and archived minima.
    # No stationary-point search, seed generation or model selection.
    folder=HERE.parent/"experiment005"/"outputs"
    rows=read(folder/"illustration_series.csv");roots=read(folder/"stationary.csv")
    x,f,y=(np.array([float(r[k]) for r in rows]) for k in ("x","signal","observation"))
    D=np.diff(np.eye(len(y)),n=3,axis=0)
    _,s,vt=svd(D,full_matrices=False,lapack_driver="gesvd");rho=s*s;V=vt.T;B=V**2;z=V.T@y
    ts=np.linspace(-15,35,6001);w=expit(np.log(rho)[:,None]+ts);Q=(V@(w*z[:,None]))/(B@w)
    for r in roots:
        if r["type"] != "min":
            continue
        wr=expit(np.log(rho)+float(r["log_lambda"]));q=(V@(wr*z))/(B@wr)
        np.testing.assert_allclose([wr.mean(),np.sqrt(np.mean(q*q))],[float(r["smoothness"]),float(r["cv_rmse"])],rtol=1e-8,atol=1e-10)
        r["fit"] = y-V@(wr*z)
    plot_beta(x, f, y, w.mean(axis=0), np.sqrt(np.mean(Q*Q, axis=0)), roots)


def plot_beta(x, f, y, smoothness, rmse, roots):
    fig,(a,b)=plt.subplots(1,2,figsize=(7.15,3.50),layout="constrained")
    a.scatter(x,y,s=12,color="#999999",label="Observations");a.plot(x,f,"k--",label="Signal")
    mins=[r for r in roots if r["type"]=="min"]
    def mark_stationary_point(row, name, color, marker, alpha=1.0):
        smoothness = float(row["smoothness"])
        penalty = float(row["lambda_"])
        label = f"{name}\n$s={smoothness:.4f}$\n$\\lambda={penalty:.4f}$"
        b.scatter(smoothness, float(row["cv_rmse"]), s=22, color=color,
                  marker=marker, alpha=alpha, label=label, zorder=3, clip_on=False)

    curve, = b.plot(smoothness,rmse,color="#222222",label="CV RMSE")
    for j,r in enumerate(mins):
        name = f"Minimum {j+1}"
        color, alpha = COLORS[j%4], ALPHAS[j%4]
        a.plot(x,r["fit"],color=color,alpha=alpha,label=name,marker="None",linestyle="-")
        mark_stationary_point(r, name, color, ("o", "^")[j], alpha)
    a.set(xlabel="$x$",ylabel="Value",ylim=(-1, 5),yticks=range(-1, 5),title="(a) Competing trend fits")
    for r in roots:
        if r["type"] == "max":
            mark_stationary_point(r, "Maximum", "#777777", "s")
    for ax in (a, b):
        ax.legend(loc="upper center", ncols=4, frameon=False, fontsize=7,
                  handlelength=1.6, handletextpad=0.4, columnspacing=1.0 if ax is a else 0.7,
                  borderaxespad=0.2, borderpad=0.2)
    b.set(xlabel="Normalized smoothness",ylabel="CV RMSE",ylim=(0.50, 1.10),yticks=np.linspace(0.50, 1.00, 6),title="(b) Detected stationary points")
    b.yaxis.set_major_formatter("{x:.2f}")
    if rmse.max() > b.get_ylim()[1]:
        # Reserve the area above the last tick for the horizontal legend.
        curve.set_clip_path(plt.Rectangle((0, .5), 1, .5, transform=b.transData))
        inset = b.inset_axes([.22, .43, .47, .24])
        inset.plot(smoothness, rmse, color="#222222", lw=1, marker="None")
        inset.set(xlim=(0, 1.03), ylim=(0, 20), xticks=[0, .5, 1], yticks=[0, 10, 20])
        inset.set_title("Full CV RMSE profile", fontsize=7, pad=2)
        style_axes(inset, offset=2)
        inset.tick_params(labelsize=7, length=2, pad=2)
    # Clip observations to the specified value window, keeping all data in the fits.
    for artist in a.collections:
        artist.set_clip_on(True)
    for ax in (a,b):
        style_axes(ax)
    save(fig,"beta_illustration")
def forecast_figure():
    folder=HERE.parent/"experiment021"/"outputs";verify(folder)
    source=read(folder/"linear_forecast_series.csv");rows=read(folder/"forecast.csv")
    ORDERS=(1,2,3);CRITERIA=CS;n=89
    x=np.array([float(r["x"]) for r in source]);f=np.array([float(r["signal"]) for r in source]);y=np.array([float(r["observation"]) for r in source])
    paths={(d,c):np.array([float(r[f"d{d}_{c}"]) for r in source]) for d in ORDERS for c in CRITERIA}
    for row in rows:
        path=paths[int(row["d"]),row["criterion"]]
        for key,sel in (("history_rmse",slice(None,n)),("future_rmse",slice(n,None))):
            np.testing.assert_allclose(np.sqrt(np.mean((path[sel]-f[sel])**2)),float(row[key]),rtol=1e-10,atol=1e-12)
    spec=importlib.util.spec_from_file_location("forecast_style",HERE.parent/"experiment018"/"run.py")
    style=importlib.util.module_from_spec(spec);spec.loader.exec_module(style);style.ORDERS=ORDERS
    # Preserve the three-panel layout. Do not clip the RMSE bars at 7:
    # third-order errors exceed 130. Label small bars with their true values.
    fig=plt.figure(figsize=(7.15,3.8),layout="constrained")
    gs=fig.add_gridspec(2,2,width_ratios=[1.42,1])
    a=fig.add_subplot(gs[:,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,1])
    style.pathpanel(a,x,f,y,paths,"cv",True)
    for line,col,alpha in zip(a.lines[-3:],COLORS,ALPHAS):
        line.set_color(col);line.set_alpha(alpha);line.set_marker("None");line.set_linestyle("-")
    a.set_title("(a) CV-selected fits (zoom)")
    a.legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    for ax,key,title in [(b,"history_rmse","(b) Historical RMSE"),(cax,"future_rmse","(c) Future RMSE")]:
        maximum=max(float(r[key]) for r in rows)
        for i,(c,col) in enumerate(zip(CRITERIA,COLORS[:3])):
            vals=[float(next(r[key] for r in rows if int(r["d"])==d and r["criterion"]==c)) for d in ORDERS]
            bars=ax.bar(np.array(ORDERS)+(i-1)*.25,vals,.25,color=col,alpha=ALPHAS[i],label=c.upper(),rasterized=True)
            if key=="future_rmse":
                ax.bar_label(bars,labels=[f"{v:.3g}" for v in vals],padding=2,fontsize=6,rotation=90)
        ax.set(title=title,xticks=ORDERS,ylabel="Signal RMSE",xlim=(.45,3.55),ylim=(0,1.30*maximum),yscale="linear")
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    b.legend(frameon=False,ncol=3,fontsize=7,loc="upper center")
    cax.set_xlabel("Difference order $d$")
    assert all(ax.get_yscale()=="linear" for ax in (a,b,cax))
    for artist in a.collections:artist.set_clip_on(False)
    for ax in (a,b,cax):style_axes(ax)
    for ax in (b, cax):
        ax.spines["bottom"].set_visible(False)
    save(fig,"linear_forecast")
def main():
    OUT.mkdir(exist_ok=False)
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    palette=configure_palette()
    scales=timing();beta_figure();forecast_figure()
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment031",timing_source="Experiment027",offset_points=5,points=840,scales=scales,palette=palette,export_dpi=600,forecast_paths=9,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}),indent=2)+"\n",encoding="utf-8")
    print("840 timing points and scales unchanged; nine archived forecast paths verified; fixed beta illustration reproduced; detached axes, endpoint-bounded spines, unclipped markers and requested palette applied.")
if __name__=="__main__":main()
