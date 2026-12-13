"""Postprocessing only: paired equality lines and masked crossover maps.
Uses archived Experiment011 measurements; does not execute a numerical search."""
from pathlib import Path
import csv,json,hashlib
from itertools import product
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator,FuncFormatter
HERE=Path(__file__).resolve().parent
SRC=HERE/"outputs";OUT=HERE/"crossover_figures";OUT.mkdir(exist_ok=False)
manifest=json.loads((SRC/"manifest.json").read_text())
for name,sha in manifest["hashes"].items():
    data=(SRC/name).read_bytes();lf=data.replace(b"\r\n",b"\n")
    assert any(hashlib.sha256(z).hexdigest()==sha for z in ([data,lf,lf.replace(b"\n",b"\r\n")] if name.endswith(".csv") else [data])),name
with (SRC/"raw.csv").open(encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
assert len(rows)==7680
fields=("n","d","replicate","trend","sigma","criterion","backend","optimizer","coordinate")
lookup={}
for z in rows:
    for k in ("n","d","replicate"):z[k]=int(z[k])
    z["sigma"]=float(z["sigma"])
    z["qual"]=z["status"]=="ok" and z["gap_pct"]!="" and float(z["gap_pct"])<=.01
    assert z["qual"]==bool(int(z["quality_pass"]))
    z["time"]=float(z["total_ms"]) if z["total_ms"] else np.nan
    k=tuple(z[f] for f in fields);assert k not in lookup;lookup[k]=z
assert sum(z["qual"] for z in rows)==4632
NS=[64,128,256,512];SIG=[.125,.25,.5,1.,2.];REP=[1,2]
TRENDS=["linear","beta"];CRIT=["cv","gcv"];COORD=["log-lambda","smoothness"]
BACK=["Right","Gram","Banded","SVD"];NAMES=dict(Right="Right-only",Gram="Gram",Banded="Banded",SVD="Two-sided SVD")
COL=dict(Right="#0072B2",Gram="#CC79A7",Banded="#D55E00",SVD="#009E73")
OPT=["Grid-10","Grid-50","Grid-100","Brent-bounded","Brent-root","Newton"]
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"pdf.fonttype":42,"svg.fonttype":"none","axes.spines.top":False,"axes.spines.right":False})
gallery=PdfPages(OUT/"gallery.pdf")
records=[];cross=[]
def save(fig,name):
    for ext in ("pdf","svg","png"):fig.savefig(OUT/f"{name}.{ext}",dpi=220)
    gallery.savefig(fig);plt.close(fig)
def get(n,rep,tr,sig,c,b,o,s):
    return lookup[(n,3,rep,tr,sig,c,b,o,s)]
def ratio(a,b):
    if a["qual"] and b["qual"] and a["time"]>0 and b["time"]>0:
        return np.log2(a["time"]/b["time"])
    return np.nan
def calc(kind,n,tr,sig,c,b,o,s,compare):
    rr=[]
    for rep in REP:
        if kind=="backend":
            a=get(n,rep,tr,sig,c,b,o,s);z=get(n,rep,tr,sig,c,"Right",o,s)
        elif kind=="coordinate":
            a=get(n,rep,tr,sig,c,b,o,"smoothness");z=get(n,rep,tr,sig,c,b,o,"log-lambda")
        else:
            a=get(n,rep,tr,sig,c,b,compare,s);z=get(n,rep,tr,sig,c,b,o,s)
        rr.append(ratio(a,z))
    return rr
def summarize(rr,meta):
    good=np.asarray([q for q in rr if np.isfinite(q)])
    v=float(np.median(good)) if len(good) else np.nan
    records.append(dict(**meta,log2_median=v,ratio=2**v,joint_qualified=len(good),total=len(rr),
        min_log2=float(good.min()) if len(good) else np.nan,max_log2=float(good.max()) if len(good) else np.nan))
    return v,len(good)
def meta(kind,n,tr,sig,c,b,o,s,compare):
    return dict(kind=kind,n=n,trend=tr,sigma=sig,criterion=c,backend=b,optimizer=o,coordinate=s,comparator=compare)
def line(ax,series,label,col,marker):
    # Only compare fully paired cells; a single qualified stream is shown as open and not joined.
    v=[];lo=[];hi=[];partial=[]
    for n,rr in zip(NS,series):
        good=np.asarray([q for q in rr if np.isfinite(q)])
        if len(good)==2:v.append(float(np.median(good)));lo.append(good.min());hi.append(good.max());partial.append(np.nan)
        else:v.append(np.nan);lo.append(np.nan);hi.append(np.nan);partial.append(float(good[0]) if len(good) else np.nan)
    ax.plot(NS,v,color=col,marker=marker,lw=1.4,ms=4,label=label)
    ax.fill_between(NS,lo,hi,color=col,alpha=.13)
    ax.scatter(NS,partial,facecolors="none",edgecolors=col,marker=marker,s=29,zorder=4)
def axis(ax):
    ax.axhline(0,color="#333333",ls="--",lw=.9,zorder=0)
    ax.axhspan(np.log2(1/1.1),np.log2(1.1),color="#777777",alpha=.10,zorder=0)
    ax.set_xscale("log",base=2);ax.set_xticks(NS,NS);ax.set_xlim(57,575)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:f"{2**x:.2g}"))
    ax.set_xlabel("$n$");ax.grid(axis="y",alpha=.13)
# Equality line for each backend at fixed signal/noise/optimizer. Shaded range is two observations, not CI.
fig,axes=plt.subplots(2,2,figsize=(7.15,4.5),layout="constrained",sharex=True,sharey=True)
for ax,(tr,c) in zip(axes.flat,product(TRENDS,CRIT)):
    for b in BACK:
        series=[]
        for n in NS:
            rr=calc("coordinate",n,tr,.5,c,b,"Brent-bounded","S/log-lambda","S/log-lambda")
            summarize(rr,meta("coordinate",n,tr,.5,c,b,"Brent-bounded","S/log-lambda","S/log-lambda"));series.append(rr)
        line(ax,series,NAMES[b],COL[b],"o")
    axis(ax);ax.set_title(tr.capitalize()+" / "+c.upper());ax.set_ylabel("Smoothness / log-penalty time")
handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc="outside upper center",ncol=4,frameon=False)
save(fig,"coordinate_equal_time")
# Runtime comparison between competing backends, fixed optimizer, separate coordinates and criteria.
for tr in TRENDS:
    fig,axes=plt.subplots(2,2,figsize=(7.15,4.5),layout="constrained",sharex=True,sharey=True)
    for ax,(c,s) in zip(axes.flat,product(CRIT,COORD)):
        for b in BACK[1:]:
            series=[]
            for n in NS:
                rr=calc("backend",n,tr,.5,c,b,"Brent-bounded",s,"Right")
                summarize(rr,meta("backend",n,tr,.5,c,b,"Brent-bounded",s,"Right"));series.append(rr)
            line(ax,series,NAMES[b]+" / Right",COL[b],"o")
        axis(ax);ax.set_title(c.upper()+" / "+s);ax.set_ylabel("Comparator / Right time")
    handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc="outside upper center",ncol=3,frameon=False)
    save(fig,"backend_equal_time_"+tr)
# Crossovers: only fully paired nodes, no contours drawn across missing data.
# Show all five observed levels as equally spaced log2 sigma (powers of two).
for kind in ("coordinate","backend","optimizer"):
    for c,s in ([(c,"S/log-lambda") for c in CRIT] if kind=="coordinate" else list(product(CRIT,COORD))):
        opts=BACK if kind=="coordinate" else BACK[1:] if kind=="backend" else ["Grid-100","Brent-root","Newton"]
        fig,axes=plt.subplots(2,len(opts),figsize=(7.15,4.35),layout="constrained",sharex=True,sharey=True,squeeze=False)
        for i,tr in enumerate(TRENDS):
            for j,item in enumerate(opts):
                ax=axes[i,j];A=np.full((len(SIG),len(NS)),np.nan);K=np.zeros_like(A,int)
                for k,sig in enumerate(SIG):
                    for l,n in enumerate(NS):
                        b=item if kind!="optimizer" else "Right";o="Brent-bounded"
                        compare="S/log-lambda" if kind=="coordinate" else "Right" if kind=="backend" else item
                        rr=calc(kind,n,tr,sig,c,b,o,s,compare)
                        v,count=summarize(rr,meta(kind,n,tr,sig,c,b,o,s,compare))
                        K[k,l]=count
                        if count==2:A[k,l]=v
                cm=plt.get_cmap("RdBu").copy();cm.set_bad("#e8e8e8")
                im=ax.imshow(np.ma.masked_invalid(A),origin="lower",aspect="auto",cmap=cm,norm=TwoSlopeNorm(vmin=-4,vcenter=0,vmax=4))
                # Only within a measured rectangle with all four vertices eligible.
                for k in range(len(SIG)-1):
                    for l in range(len(NS)-1):
                        cell=A[k:k+2,l:l+2]
                        if np.all(np.isfinite(cell)) and cell.min()<0<cell.max():
                            cs=ax.contour([l,l+1],[k,k+1],cell,levels=[0],colors="#111111",linewidths=1.4,corner_mask=False)
                            for seg in cs.allsegs[0]:
                                for x,y in seg:
                                    cross.append(dict(kind=kind,criterion=c,coordinate=s,trend=tr,comparison=item,n_interp=2**(6+x),sigma_interp=.125*2**y,cell_n_low=NS[l],cell_sigma_low=SIG[k]))
                for k in range(len(SIG)):
                    for l in range(len(NS)):
                        v=A[k,l]
                        ax.text(l,k,f"{2**v:.2g}" if np.isfinite(v) else f"{K[k,l]}/2",ha="center",va="center",fontsize=7,
                                color="white" if np.isfinite(v) and abs(v)>2.3 else "#202020")
                ax.set_title((NAMES[item] if item in NAMES else item),fontsize=9)
                ax.set_xticks(range(4),NS);ax.set_yticks(range(5),[f"{x:g}" for x in SIG])
                if j==0:ax.set_ylabel(tr+" / noise SD")
                if i==1:ax.set_xlabel("$n$")
        fig.colorbar(im,ax=axes,shrink=.74,label="log2 time ratio (clipped at ±4)")
        fig.suptitle(c.upper()+" / "+s+" / "+kind+" ratios",fontsize=10)
        save(fig,"crossover_"+kind+"_"+c+"_"+s.replace("/","-"))
# Qualification dashboard: full validity vs quality pass, all attempted searches.
fig,axes=plt.subplots(1,2,figsize=(7.15,3.35),layout="constrained")
for ax,metric,title in zip(axes,("status","qual"),("Numerical validity","Validity and objective quality")):
    a=np.zeros((len(BACK)*2,len(OPT)))
    for i,(b,s) in enumerate(product(BACK,COORD)):
        for j,o in enumerate(OPT):
            g=[z for z in rows if z["backend"]==b and z["coordinate"]==s and z["optimizer"]==o]
            assert len(g)==160
            a[i,j]=sum(z["status"]=="ok" if metric=="status" else z["qual"] for z in g)/len(g)
    im=ax.imshow(a,aspect="auto",vmin=0,vmax=1,cmap="Blues")
    for i,j in product(range(a.shape[0]),range(a.shape[1])):
        ax.text(j,i,f"{100*a[i,j]:.0f}%",ha="center",va="center",fontsize=7,color="white" if a[i,j]>.65 else "#222222")
    ax.set_xticks(range(len(OPT)),[o.replace("Brent-","B-") for o in OPT],rotation=35,ha="right")
    ax.set_yticks(range(8),[NAMES[b]+(" / t" if s=="log-lambda" else " / S") for b,s in product(BACK,COORD)],fontsize=8)
    ax.set_title(title)
fig.colorbar(im,ax=axes,shrink=.75,label="Fraction of attempts")
save(fig,"qualification_dashboard")
gallery.close()
def write(name,rs,fields):
    with (OUT/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rs)
write("paired_ratios.csv",records,list(records[0]))
write("interpolated_crossings.csv",cross,["kind","criterion","coordinate","trend","comparison","n_interp","sigma_interp","cell_n_low","cell_sigma_low"])
# Selected example and audited counts for article.
example=[]
for n in NS:
    rr=calc("coordinate",n,"beta",.5,"cv","Right","Brent-bounded","S/log-lambda","S/log-lambda")
    assert all(np.isfinite(rr));example.append(2**float(np.median(rr)))
text=[r"\subsection{Equality lines and computational crossover maps}",
r"To display practical computational parity, we form the log-time ratio $L_i=\log_2(T_{A,i}/T_{B,i})$ for each matched series, where both runs are numerically valid and satisfy the relative score-gap tolerance $10^{-4}$. We summarize by the median of the paired log ratios, not the ratio of two independently aggregated times. The equality line is $L=0$ (ratio one); a reciprocal ten-percent band, $1/1.1\le T_A/T_B\le1.1$, serves as a descriptive near-parity region, not a statistical equivalence test. Connected lines require both pilot streams to qualify; translucent ranges show their observed minimum and maximum, not confidence intervals. Open points denote only one qualifying stream; missing points are not plotted.",
f"For beta-mixture CV at noise SD 0.5 with bounded Brent and the right-only backend, the smoothness-to-log-penalty ratios at $n=64,128,256,512$ are {', '.join(f'{x:.2f}' for x in example)}, respectively. The coordinate penalty declines across these observed sizes, but no equality crossing occurs in this particular slice. This does not justify extrapolating a crossover size.",
r"In the two-factor maps, each colored node represents two jointly qualified paired measurements. A black zero contour is linearly interpolated only within rectangles with four qualifying corners and a strict observed sign change. It is an exploratory boundary, not an additional measured result or a universal threshold; no contours are drawn through missing nodes. Grey cells report qualifying counts rather than artificial zero times. The shared diverging color scale is centered on equality; numeric labels are ratios. The supplementary crossover gallery includes backend, coordinate and optimizer comparisons for both criteria.",
r"The qualification dashboard provides the denominator for interpreting the timing results. In Experiment011, 912 searches have partial-domain status and 247 fail parity; a further 1,889 fully valid searches exceed the quality threshold. Hence complete runtime comparisons cannot be made indiscriminately across all combinations."]
for slug,cap in [
("coordinate_equal_time","Coordinate equality lines for bounded Brent at noise SD 0.5. Ratios above one favor log-penalty; the dashed line is equality, the grey band is descriptive near-parity, and ranges show two observed streams."),
("crossover_coordinate_cv_S-log-lambda","Computational crossover map for CV bounded Brent. Ratios above one favor log-penalty. A black line, where present, is a locally interpolated equality contour; grey nodes lack two qualified pairs."),
("crossover_optimizer_cv_log-lambda","Optimizer crossover map for the right-only backend, CV and log-penalty. Each comparator is divided by bounded Brent time. Ratios above one favor bounded Brent; the black equality contour is local interpolation."),
("qualification_dashboard","Numerical validity and joint validity--accuracy qualification, over all 160 attempts per backend--coordinate--optimizer cell; both criteria, trends, noise levels, sample sizes and development streams are included.")]:
    text.extend([r"\begin{figure*}[t]\centering",r"\includegraphics[width=.95\textwidth]{experiments/experiment011/crossover_figures/"+slug+r".pdf}",r"\caption{"+cap+r"}\label{fig:"+slug.replace("_","-")+r"}\end{figure*}"])
(OUT/"findings.tex").write_text("\n".join(text)+"\n",encoding="utf-8")
(OUT/"manifest.json").write_text(json.dumps(dict(source_raw_sha256=manifest["hashes"]["raw.csv"],rows=len(rows),qualified=4632,
    paired_summary_rows=len(records),interpolated_contour_vertices=len(cross),example_ratios=example,
    hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in OUT.iterdir()}),indent=2)+"\n",encoding="utf-8")
print("Crossover figures generated, no searches rerun.",flush=True)
