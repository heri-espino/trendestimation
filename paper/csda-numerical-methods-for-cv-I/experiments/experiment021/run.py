"""Final linear-only forecast presentation; no numerical reoptimization."""
import csv, hashlib, importlib.util, json, platform
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; OUT=HERE/"outputs"
spec=importlib.util.spec_from_file_location("forecast_style",HERE.parent/"experiment018"/"run.py")
style=importlib.util.module_from_spec(spec);spec.loader.exec_module(style)
ORDERS=(1,2,3); CRITERIA=("cv","gcv","sure"); n=89
def read(path):
    with path.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def main():
    OUT.mkdir(exist_ok=False);style.OUT=OUT;style.ORDERS=ORDERS
    folder=HERE.parent/"experiment020"/"outputs"
    manifest=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,h in manifest["hashes"].items():
        b=(folder/name).read_bytes()
        assert h in (hashlib.sha256(b).hexdigest(),hashlib.sha256(b.replace(b"\r\n",b"\n")).hexdigest()),name
    source=read(folder/"linear_forecast_series.csv")
    rows=[r for r in read(folder/"forecast.csv") if r["signal"]=="linear" and int(r["d"]) in ORDERS]
    x=np.array([float(r["x"]) for r in source]);f=np.array([float(r["signal"]) for r in source]);y=np.array([float(r["observation"]) for r in source])
    paths={}
    for row in rows:
        d=int(row["d"]);c=row["criterion"];path=np.array([float(r[f"d{d}_{c}"]) for r in source]);paths[d,c]=path
        np.testing.assert_allclose(float(row["mu"]),np.diff(y[:n],n=d).mean(),rtol=1e-10,atol=1e-12)
        np.testing.assert_allclose(np.diff(path[n-1:],n=d),float(row["mu"]),atol=5e-8,rtol=0)
        for name,sel in (("history_rmse",slice(None,n)),("future_rmse",slice(n,None))):
            np.testing.assert_allclose(np.sqrt(np.mean((path[sel]-f[sel])**2)),float(row[name]),rtol=1e-10,atol=1e-12)
    assert len(rows)==len(paths)==9
    plt=style.plt
    plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix","font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"svg.fonttype":"none"})
    # Preserve the three-panel layout. Do not clip the RMSE bars at 7:
    # third-order errors exceed 130. Label small bars with their true values.
    fig=plt.figure(figsize=(7.15,3.8),layout="constrained")
    gs=fig.add_gridspec(2,2,width_ratios=[1.42,1])
    a=fig.add_subplot(gs[:,0]);b=fig.add_subplot(gs[0,1]);cax=fig.add_subplot(gs[1,1])
    style.pathpanel(a,x,f,y,paths,"cv",True)
    a.set_title("(a) CV-selected fits (zoom)")
    a.legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
    for ax,key,title in [(b,"history_rmse","(b) Historical RMSE"),(cax,"future_rmse","(c) Future RMSE")]:
        maximum=max(float(r[key]) for r in rows)
        for i,(c,col) in enumerate(zip(CRITERIA,style.COLORS)):
            vals=[float(next(r[key] for r in rows if int(r["d"])==d and r["criterion"]==c)) for d in ORDERS]
            bars=ax.bar(np.array(ORDERS)+(i-1)*.25,vals,.25,color=col,label=c.upper())
            if key=="future_rmse":
                ax.bar_label(bars,labels=[f"{v:.3g}" for v in vals],padding=2,fontsize=6,rotation=90)
        ax.set(title=title,xticks=ORDERS,ylabel="Signal RMSE",xlim=(.45,3.55),ylim=(0,1.30*maximum),yscale="linear")
        ax.grid(axis="y",alpha=.18);ax.set_axisbelow(True)
    b.legend(frameon=False,ncol=3,fontsize=7,loc="upper center")
    cax.set_xlabel("Difference order $d$")
    assert all(ax.get_yscale()=="linear" for ax in (a,b,cax))
    style.save(fig,"linear_forecast")
    # Supplemental path plots for all three selectors: both zoom and full linear range.
    for zoom in (True,False):
        fig,axes=plt.subplots(1,3,figsize=(9.5,3.5),layout="constrained",sharey=True)
        for ax,c in zip(axes,CRITERIA):
            style.pathpanel(ax,x,f,y,paths,c,True);ax.set_title(c.upper())
            if not zoom:
                lo=min(float(np.min(v)) for v in paths.values());hi=max(float(np.max(v)) for v in paths.values())
                ax.set_ylim(min(-1,lo),max(6,hi)*1.04)
            if ax is not axes[0]:ax.set_ylabel("")
            assert ax.get_yscale()=="linear"
        axes[0].legend(ncol=2,fontsize=7,frameon=False,loc="upper left")
        style.save(fig,"linear_all_selectors_zoom" if zoom else "linear_full_range")
    style.write("forecast.csv",rows)
    style.write("linear_forecast_series.csv",[dict(t=r["t"],x=r["x"],signal=r["signal"],observation=r["observation"],region=r["region"],**{f"d{d}_{c}":r[f"d{d}_{c}"] for d in ORDERS for c in CRITERIA}) for r in source])
    style.write("selected.csv",[min((r for r in rows if r["criterion"]==c),key=lambda r:float(r["score"])) for c in CRITERIA])
    (OUT/"manifest.json").write_text(json.dumps(dict(experiment="Experiment021",source="Experiment020",orders=ORDERS,criteria=CRITERIA,paths=9,points=1152,linear_axes=True,rmse_bars_unclipped=True,python=platform.python_version(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir()}),indent=2)+"\n")
    print("Nine archived paths verified; all forecast and RMSE axes linear.",flush=True)
if __name__=="__main__":main()
