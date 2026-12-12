"""Reproducible paired landscapes from measured rows, not interpolated predictions."""
from pathlib import Path
import csv,gzip,hashlib,json,sys
from collections import defaultdict,Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
HERE=Path(__file__).resolve().parent;PAPER=HERE.parents[1]
PILOT="--frozen" not in sys.argv
SRC=HERE/"outputs" if PILOT else PAPER/"experiments/experiment010/outputs"
OUT=HERE/("figures" if PILOT else "frozen_gallery");OUT.mkdir(exist_ok=True)
manifest=json.loads((SRC/"manifest.json").read_text())
for name,sha in manifest["hashes"].items():
    v=(SRC/name).read_bytes();lf=v.replace(b"\r\n",b"\n")
    assert any(hashlib.sha256(w).hexdigest()==sha for w in ([v,lf,lf.replace(b"\n",b"\r\n")] if name.endswith(".csv") else [v])),name
def read(path):
    op=gzip.open if path.suffix==".gz" else open
    with op(path,"rt",encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
rows=read(SRC/"raw.csv")
for z in rows:
    z["n"]=int(z["n"]);z["d"]=int(z["d"]);z["seed"]=int(z["seed"])
    z["sigma"]=float(z.get("sigma",.5));z["trend"]=z.get("trend","beta")
    z["time"]=float(z["total_ms"]) if z["total_ms"] else np.nan
    z["gap"]=float(z["gap_pct"]) if z["gap_pct"] else np.nan
    z["qual"]=z["status"]=="ok" and np.isfinite(z["gap"]) and z["gap"]<=.01
ns=sorted({z["n"] for z in rows});sigmas=sorted({z["sigma"] for z in rows})
methods=list(manifest["methods"] if PILOT else manifest["optimizers"])
backs=["Right","Gram","Banded","SVD"];coords=["log-lambda","smoothness"];crit=["cv","gcv"]
trends=["linear","beta"] if PILOT else ["beta"]
names={"Right":"Right-only","Gram":"Gram","Banded":"Banded","SVD":"Two-sided"}
colors=dict(Right="#0072B2",Gram="#CC79A7",Banded="#D55E00",SVD="#009E73")
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"pdf.fonttype":42,"svg.fonttype":"none",
    "axes.spines.top":False,"axes.spines.right":False})
gallery=PdfPages(OUT/"gallery.pdf");records=[]
def save(fig,slug):
    for ext in ("pdf","png","svg"):fig.savefig(OUT/f"{slug}.{ext}",dpi=200)
    gallery.savefig(fig);plt.close(fig)
def select(**kw):return [z for z in rows if all(z[k]==v for k,v in kw.items())]
def med(x):return float(np.median(x)) if len(x) else np.nan
def key(z,exclude):
    return tuple(z[k] for k in ("n","d","seed","trend","sigma","criterion","coordinate","optimizer","backend") if k not in exclude)
def paired(a,b,exclude):
    A={key(z,exclude):z for z in a};B={key(z,exclude):z for z in b};keys=A.keys()&B.keys()
    return [(A[k],B[k]) for k in keys if A[k]["qual"] and B[k]["qual"] and A[k]["time"]>0 and B[k]["time"]>0],len(keys)
def ratio(a,b,exclude):
    pairs,total=paired(a,b,exclude)
    q=med([np.log2(x["time"]/y["time"]) for x,y in pairs])
    return q,len(pairs),total
def heat(ax,a,ann,x,y,title,kind):
    arr=np.array(a,float);v=np.ma.masked_invalid(arr)
    cm=plt.get_cmap("RdBu" if kind=="ratio" else "viridis").copy();cm.set_bad("#eeeeee")
    norm=TwoSlopeNorm(vmin=-4,vcenter=0,vmax=4) if kind=="ratio" else None
    im=ax.imshow(v,aspect="auto",origin="lower",cmap=cm,norm=norm)
    ax.set_xticks(range(len(x)),x);ax.set_yticks(range(len(y)),y);ax.set_title(title)
    for i in range(len(y)):
        for j in range(len(x)):
            z=arr[i,j];ax.text(j,i,ann[i][j],ha="center",va="center",fontsize=6.7,
                color="white" if np.isfinite(z) and (im.norm(z)<.22 or (kind=="ratio" and im.norm(z)>.78)) else "#222222")
    return im
def ratio_text(q,k,t):return f"{2**q:.1f}x\n{k}/{t}" if np.isfinite(q) else f"—\n0/{t}"
# Equal-series speedup heatmaps, same n/optimizer/criterion/coordinate.
for c in crit:
    for s in coords:
        fig,axes=plt.subplots(1,3,figsize=(7.15,4.0),layout="constrained",sharey=True)
        for ax,b in zip(axes,backs[1:]):
            a=[];ann=[]
            for o in methods:
                v=[];txt=[]
                for n in ns:
                    kw=dict(n=n,criterion=c,coordinate=s,trend="beta",sigma=.5,optimizer=o)
                    q,k,t=ratio(select(backend=b,**kw),select(backend="Right",**kw),("backend",))
                    v.append(q);txt.append(ratio_text(q,k,t));records.append(dict(figure="backend",criterion=c,coordinate=s,trend="beta",sigma=.5,n=n,optimizer=o,comparison=b,log2_ratio=q,joint_valid=k,pairs=t))
                a.append(v);ann.append(txt)
            im=heat(ax,a,ann,ns,methods,names[b]+"/Right","ratio");ax.set_xlabel("$n$")
        fig.colorbar(im,ax=axes,shrink=.7,label="log2 ratio (colour clipped at ±4)")
        fig.suptitle(c.upper()+" / "+s+" / beta, sigma=0.5",fontsize=10)
        save(fig,f"paired_backend_{c}_{s}")
fig,axes=plt.subplots(2,3,figsize=(7.15,4.8),layout="constrained")
for ax,(c,b) in zip(axes.flat,[(c,b) for c in crit for b in backs[1:]]):
    pairs,total=paired(select(criterion=c,backend=b),select(criterion=c,backend="Right"),("backend",))
    for s,m in zip(coords,("o","^")):
        g=[(x,y) for x,y in pairs if x["coordinate"]==s]
        ax.scatter([y["time"] for x,y in g],[x["time"] for x,y in g],s=9,alpha=.45,marker=m,label=s,color=colors[b])
    if pairs:
        v=[x["time"] for x,y in pairs]+[y["time"] for x,y in pairs];lo,hi=min(v)*.8,max(v)*1.25
        ax.plot([lo,hi],[lo,hi],"k--",lw=.8);ax.set(xscale="log",yscale="log",xlim=(lo,hi),ylim=(lo,hi))
    ax.set(title=f"{c.upper()} / {names[b]} ({len(pairs)}/{total})",xlabel="Right-only (ms)",ylabel=names[b]+" (ms)")
axes[0,0].legend(frameon=False,fontsize=7);save(fig,"paired_scatter")
fig,axes=plt.subplots(2,2,figsize=(7.15,4.9),layout="constrained")
marks=["o","s","^","D","v","P","X"]
for ax,(c,s) in zip(axes.flat,[(c,s) for c in crit for s in coords]):
    for b in backs:
        for j,o in enumerate(methods):
            g=select(criterion=c,coordinate=s,backend=b,optimizer=o,n=128,trend="beta",sigma=.5)
            if not g:continue
            t=med([float(z["elapsed_ms"]) for z in g]);gap=med([max(1e-10,z["gap"]/100) for z in g if np.isfinite(z["gap"])])
            if np.isfinite(gap):
                q=sum(z["qual"] for z in g)/len(g)
                ax.scatter(t,gap,s=26,marker=marks[j%7],edgecolors=colors[b],facecolors=colors[b] if q==1 else "none")
    ax.axhline(1e-4,color="#555555",ls="--",lw=.7);ax.set(xscale="log",yscale="log",title=c.upper()+" / "+s,xlabel="Median elapsed (ms)",ylabel="Median gap (floored)")
handles=[Line2D([0],[0],marker="o",ls="",color=colors[b],label=names[b]) for b in backs]+[Line2D([0],[0],marker=marks[j%7],ls="",color="#555555",label=o) for j,o in enumerate(methods)]
fig.legend(handles=handles,loc="outside upper center",ncol=4,frameon=False,fontsize=7);save(fig,"time_quality")
if PILOT:
    by=defaultdict(list)
    for z in read(SRC/"series.csv.gz"):
        if z["series_id"].startswith("n256-r01-"):by[z["series_id"]].append(z)
    fig,axes=plt.subplots(2,5,figsize=(7.15,3.7),sharex=True,sharey=True,layout="constrained")
    for i,trend in enumerate(trends):
        for j,sig in enumerate(sigmas):
            ax=axes[i,j];g=by[f"n256-r01-{trend}-sd{sig:g}"]
            ax.scatter([float(z["x"]) for z in g],[float(z["observation"]) for z in g],s=3,color="#999999",alpha=.6)
            ax.plot([float(z["x"]) for z in g],[float(z["signal"]) for z in g],color="#0072B2",lw=1.1)
            ax.set_title(f"$\\sigma={sig:g}$");ax.set_xlabel("$x$")
            if j==0:ax.set_ylabel(trend.capitalize())
    save(fig,"data_noise")
    for c in crit:
        # Same x/y factors, absolute costs in separate coordinate panels, and paired coordinate ratio.
        for s in coords+["ratio"]:
            fig,axes=plt.subplots(2,4,figsize=(7.15,4.2),layout="constrained",sharex=True,sharey=True)
            for i,trend in enumerate(trends):
                for j,b in enumerate(backs):
                    ax=axes[i,j];a=[];ann=[]
                    for sig in sigmas:
                        v=[];txt=[]
                        for n in ns:
                            g=select(n=n,trend=trend,sigma=sig,criterion=c,backend=b,optimizer="Brent-bounded")
                            if s=="ratio":
                                q,k,t=ratio([z for z in g if z["coordinate"]=="smoothness"],[z for z in g if z["coordinate"]=="log-lambda"],("coordinate",))
                                v.append(q);txt.append(ratio_text(q,k,t));records.append(dict(figure="coordinate",criterion=c,coordinate="S/loglambda",trend=trend,sigma=sig,n=n,optimizer="Brent-bounded",comparison=b,log2_ratio=q,joint_valid=k,pairs=t))
                            else:
                                g=[z for z in g if z["coordinate"]==s];valid=[z for z in g if z["qual"]];t=med([z["time"] for z in valid])
                                v.append(np.log10(t) if np.isfinite(t) else np.nan);txt.append(f"{t:.1f}\n{len(valid)}/{len(g)}" if np.isfinite(t) else f"—\n0/{len(g)}")
                        a.append(v);ann.append(txt)
                    im=heat(ax,a,ann,ns,[f"{v:g}" for v in sigmas],names[b],"ratio" if s=="ratio" else "time")
                    if j==0:ax.set_ylabel(trend+" / noise SD")
                    if i==1:ax.set_xlabel("$n$")
                    if s!="ratio":fig.colorbar(im,ax=ax,shrink=.6,label="log10 ms")
            if s=="ratio":fig.colorbar(im,ax=axes,shrink=.7,label="log2 S/log-lambda (clipped)")
            fig.suptitle(c.upper()+" / "+s+" / bounded Brent; qualified count per cell",fontsize=10)
            save(fig,f"noise_landscape_{c}_{s}")
    for c in crit:
        fig=plt.figure(figsize=(7.15,5.6),layout="constrained");grids=[10,50,100]
        for j,b in enumerate(backs):
            ax=fig.add_subplot(2,2,j+1,projection="3d");xx,yy=np.meshgrid(np.log2(ns),np.log10(grids));zz=np.full(xx.shape,np.nan)
            for i,M in enumerate(grids):
                for k,n in enumerate(ns):
                    g=select(n=n,trend="beta",sigma=.5,criterion=c,coordinate="log-lambda",backend=b,optimizer=f"Grid-{M}")
                    val=med([z["time"] for z in g if z["qual"]])
                    if np.isfinite(val):zz[i,k]=np.log10(val)
            ax.plot_wireframe(xx,yy,zz,color=colors[b],linewidth=.9);mask=np.isfinite(zz)
            ax.scatter(xx[mask],yy[mask],zz[mask],color=colors[b],s=13,depthshade=False)
            ax.set(xticks=np.log2(ns),xticklabels=ns,yticks=np.log10(grids),yticklabels=grids,xlabel="$n$",ylabel="$M$",zlabel="log10(ms)",title=names[b]);ax.view_init(elev=25,azim=-130)
        save(fig,f"grid_runtime_wireframe_{c}")
    profiles=read(SRC/"profiles.csv.gz");fig,axes=plt.subplots(2,2,figsize=(7.15,4.6),layout="constrained",sharex=True,sharey=True)
    for ax,(trend,c) in zip(axes.flat,[(t,c) for t in trends for c in crit]):
        g=[z for z in profiles if z["trend"]==trend and z["criterion"]==c and int(z["n"])==256];a=[]
        for sig in sigmas:
            q=[z for z in g if float(z["sigma"])==sig];t=[float(z["log_lambda"]) for z in q]
            a.append([np.log10(max(1e-10,float(z["relative_gap"]))) for z in q])
        im=ax.imshow(a,aspect="auto",origin="lower",extent=[t[0],t[-1],-.5,len(sigmas)-.5],vmin=-8,vmax=1,cmap="viridis")
        ax.set(yticks=range(len(sigmas)),yticklabels=[f"{s:g}" for s in sigmas],title=trend+" / "+c.upper(),xlabel="log lambda",ylabel="Noise SD")
    fig.colorbar(im,ax=axes,shrink=.8,label="log10(relative gap)");save(fig,"objective_landscape")
    fig,axes=plt.subplots(2,2,figsize=(7.15,4.1),layout="constrained")
    for ax,(s,k) in zip(axes.flat,[(s,k) for s in coords for k in ("score_attempts","smoothness_evaluations")]):
        a=[];ann=[]
        for b in backs:
            v=[];txt=[]
            for o in methods:
                g=select(n=256,trend="beta",sigma=.5,criterion="cv",coordinate=s,backend=b,optimizer=o)
                q=med([float(z[k]) for z in g]);v.append(np.log10(1+q));txt.append(f"{q:.0f}")
            a.append(v);ann.append(txt)
        im=heat(ax,a,ann,[o.replace("Brent-","B-") for o in methods],[names[b] for b in backs],s+" / "+k.replace("_"," "),"time")
        ax.tick_params(axis="x",labelrotation=35);fig.colorbar(im,ax=ax,shrink=.8,label="log10(1+count)")
    save(fig,"evaluation_workload")
gallery.close()
with (OUT/"paired_summary.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
if PILOT:
    counts=Counter(z["status"] for z in rows)
    text=[r"\subsection{Paired computational landscapes: development pilot}",
       r"The visualization pilot crosses linear trend $4i/n$ and the beta mixture, five Gaussian noise standard deviations (0.125, 0.25, 0.5, 1, 2), four sample sizes and two development streams per size, with $d=3$. Standardized noise is paired across trend and noise levels, with independent streams across sizes. The 80 series are evaluated with both criteria, four backends, two coordinates, three grid sizes (10, 50, 100) and three refiners (bounded Brent, Brent root, Newton), for 7,680 searches. Reference scores use 4,097 finite log-spaced points and local refinement, not a global certificate. Qualification requires full numerical validity and a relative score gap at most $10^{-4}$. A timing ratio is computed within each matched series before taking the median, conditional on both searches qualifying. This two-stream pilot is descriptive, not confirmation.",
       f"Of {len(rows):,} measured searches, {counts['ok']:,} are fully valid and {sum(z['qual'] for z in rows):,} satisfy both validity and score-gap conditions. Invalid or low-quality cases remain in the archive; grey cells have no qualified measurement. Confirmation streams are not timed."]
    for slug,cap in [("data_noise","Fixed development stream at $n=256$: two latent trends and five noise levels."),("noise_landscape_cv_log-lambda","CV bounded Brent computational landscape: median qualified milliseconds versus size and noise; cell counts out of two. Colour scales are panel-specific."),("noise_landscape_cv_ratio","Paired smoothness/log-penalty elapsed ratios for CV bounded Brent, with joint qualifying denominators."),("paired_scatter","Paired one-shot time comparisons conditional on joint qualification; dashed lines indicate equal times. Counts are joint qualified/total."),("grid_runtime_wireframe_cv","Discrete measured grid-search landscapes for CV, beta signal, noise SD 0.5 and log-penalty. Missing nodes are not qualified; no fitted surface.")]:
        text.extend([r"\begin{figure*}[t]\centering",r"\includegraphics[width=.94\textwidth]{experiments/experiment011/figures/"+slug+r".pdf}",r"\caption{"+cap+r"}\label{fig:pilot-"+slug.replace("_","-")+r"}\end{figure*}"])
    text.append("The supplementary gallery includes objective topography, time--quality tradeoffs and evaluation workload maps. These are pilot diagnostics, not inferential rankings.")
    (OUT/"findings.tex").write_text("\n".join(text)+"\n",encoding="utf-8")
(OUT/"manifest.json").write_text(json.dumps(dict(source_manifest_sha256=hashlib.sha256((SRC/"manifest.json").read_bytes()).hexdigest(),
    mode="development pilot" if PILOT else "frozen experiment010",rows=len(rows),quality_qualified=sum(z["qual"] for z in rows),
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file() and p.name!="manifest.json"}),indent=2)+"\n")
print("Gallery rendered:",OUT,flush=True)
