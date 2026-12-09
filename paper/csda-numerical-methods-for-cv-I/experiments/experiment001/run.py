"""Experiment001: order selection and held-out extrapolation on the frozen sine."""
from pathlib import Path
import csv
import hashlib
import json
import os
import numpy as np
import scipy
from scipy.optimize import minimize_scalar
from scipy.special import expit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import awesomefigures as af
from trendestimation import TrendSmoother, forecast_trend

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)
N, H, WINDOW, SIGMA = 64, 8, 8, .4
X = np.arange(N + H) * (2*np.pi/(N-1))
TRUE = np.sin(X)
Y = TRUE + SIGMA*np.random.default_rng(32).normal(size=N+H)
frozen = np.loadtxt(PAPER/"figures/cv_noisy_sine/cv_series.csv", delimiter=",", skiprows=1)
np.testing.assert_allclose(Y[:N], frozen[:,2], atol=1e-12, rtol=0)
YH = Y[:N].copy()
TH = TRUE[:N].copy()
T = np.linspace(-25, 35, 6001)
NAMES = ("CV", "GCV", "AICc", "BIC_local", "SURE", "Oracle")
rows, paths, profiles, candidates = [], {}, [], []

def rmse(a,b):
    return float(np.sqrt(np.mean((a-b)**2)))

for d in range(5):
    solver = TrendSmoother(N, order=d)
    r = N-d
    rho = solver.eigenvalues[:r]
    V = solver.eigenvectors[:, :r]
    z = V.T @ YH
    B = V**2
    log_rho = np.log(rho)

    def stats(t):
        w = np.zeros(r) if t == -np.inf else (np.ones(r) if t == np.inf else expit(t+log_rho))
        v = rho if t == -np.inf else w
        residual = V @ (w*z)
        rss = np.dot(w*z,w*z)
        L = w.sum()
        nu = N-L
        cv = np.mean(((V@(v*z))/(B@v))**2)
        gcv = N*np.sum((v*z)**2)/v.sum()**2
        log_rss = np.log(rss/N) if rss > 0 else -np.inf
        aicc = log_rss+(2*nu+1)/(L-2) if L>2 else np.inf
        bic = log_rss+nu*np.log(N)/N
        sure = rss/N+2*SIGMA**2*nu/N-SIGMA**2
        oracle = np.mean((YH-residual-TH)**2)
        return np.array([cv,gcv,aicc,bic,sure,oracle,L/r,nu])

    A = np.array([stats(t) for t in T])
    for t,a in zip(T,A):
        profiles.append([d,t,a[6],*a[:6]])

    def record(t, name, k, status):
        a = stats(t)
        lam = float(np.exp(t))
        pred = forecast_trend(YH, horizon=H, lambda_=lam, order=d, mu=0.,
                              method="local_linear", window=WINDOW)
        fit = pred.fit.trend
        w = np.zeros(r) if t == -np.inf else (np.ones(r) if t == np.inf else expit(t+log_rho))
        np.testing.assert_allclose(fit,YH-V@(w*z),rtol=1e-7,atol=1e-8)
        row = dict(order=d, criterion=name, status=status, smoothness=float(a[6]),
                   penalty=lam, objective=float(a[k]), edf=float(a[7]),
                   cv_rmse=float(np.sqrt(a[0])), trend_rmse=rmse(fit,TH),
                   forecast_signal_rmse=rmse(pred.forecast,TRUE[N:]),
                   forecast_observation_rmse=rmse(pred.forecast,Y[N:]))
        paths[(d,name)] = np.r_[fit,pred.forecast]
        return row

    for k,name in enumerate(NAMES):
        # d=0 CV and GCV are constant; choose the analytical interpolation limit.
        if d==0 and k in (0,1):
            rows.append(record(-np.inf,name,k,"flat_right_limit"))
            continue
        if d==0 and name=="BIC_local":
            continue
        ix = np.flatnonzero((A[1:-1,k]<A[:-2,k]) & (A[1:-1,k]<A[2:,k]))+1
        ts = [float(minimize_scalar(lambda t: stats(t)[k],bounds=(T[i-1],T[i+1]),
                       method="bounded",options={"xatol":1e-12}).x) for i in ix]
        for t in ts:
            candidates.append([d,name,t,*stats(t)])
        if name=="BIC_local":
            if not ts:
                continue
            best=min(ts,key=lambda t: stats(t)[k])
            status="interior_local_not_global"
        else:
            admissible=[-np.inf,*ts,float(T[np.argmin(A[:,k])]),np.inf]
            best=min(admissible,key=lambda t: stats(t)[k])
            status="right_limit" if best==-np.inf else "infinite_penalty" if best==np.inf else "best_detected"
        rows.append(record(best,name,k,status))
    rows.append(record(-np.inf,"BIC_limit",3,"unattained_infimum"))

def write_csv(name, header, data):
    with (OUT/name).open("w",newline="",encoding="utf-8") as stream:
        writer=csv.writer(stream); writer.writerow(header); writer.writerows(data)

write_csv("all_order_selections.csv",list(rows[0]),[list(row.values()) for row in rows])
write_csv("profiles.csv",["order","log_lambda","S",*NAMES],profiles)
write_csv("refined_candidates.csv",["order","criterion","log_lambda",*NAMES,"S","edf"],candidates)
write_csv("series.csv",["x","signal","observation","partition"],zip(X,TRUE,Y,["train"]*N+["test"]*H))
write_csv("fits_forecasts.csv",["x",*[f"d{d}_{c}" for d,c in paths]],zip(X,*paths.values()))
per_d = [next(row for row in rows if row["order"]==d and row["criterion"]=="CV") for d in range(5)]
joint = {name:min((row for row in rows if row["criterion"]==name),key=lambda row:(row["objective"],row["order"])) for name in NAMES if any(row["criterion"]==name for row in rows)}
assert np.isclose(per_d[3]["cv_rmse"],.424042,atol=3e-6)
assert np.isclose(per_d[3]["smoothness"],.960228,atol=2e-4)

# Use the repository's AwesomeFigures style and a STIX font, not a silent fallback.
af.set_style("elegante", palette="okabe-ito", font="STIXGeneral", use_tex=False, rasterize=False)
font = font_manager.findfont("STIXGeneral",fallback_to_default=False)
plt.rcParams.update({"font.family":"STIXGeneral","mathtext.fontset":"stix",
 "font.size":9,"axes.titlesize":10,"axes.labelsize":9,"legend.fontsize":8,
 "xtick.labelsize":8,"ytick.labelsize":8,"pdf.fonttype":42,"svg.fonttype":"none",
 "axes.spines.top":False,"axes.spines.right":False,
 "figure.facecolor":"white","axes.facecolor":"white"})
palette=af.color_palette("okabe-ito",as_hex=True)
colors=[palette[i] for i in (0,2,4,5,6)]
fig,axes=plt.subplots(2,2,figsize=(7.15,5.5),layout="constrained")
a,b,c,e=axes.flat
a.scatter(X[:N],YH,s=10,c="#999999",alpha=.55,label="Observations")
a.plot(X[:N],TH,c="#222222",lw=1.5,label="True signal")
b.plot(X,TRUE,c="#222222",lw=1.5,label="True signal")
b.scatter(X[N:],Y[N:],s=12,c="#999999",alpha=.6,label="Held-out observations")
for d,row,col in zip(range(5),per_d,colors):
    label=f"$d={d}$"
    path=paths[(d,"CV")]
    a.plot(X[:N],path[:N],c=col,lw=1.2,label=label)
    b.plot(X[N-1:],path[N-1:],c=col,lw=1.4,ls="--",label=label)
    b.plot(X[N-8:N],path[N-8:N],c=col,lw=.9,alpha=.6)
    P=np.array([p for p in profiles if p[0]==d])
    c.plot(P[:,2],np.sqrt(P[:,3]),c=col,lw=1.2,label=label)
    c.scatter(row["smoothness"],row["cv_rmse"],c=col,s=22,zorder=5)
b.axvline(X[N-1],color="#777777",ls=":",lw=.8)
b.axvspan(X[N-1],X[-1],color="#888888",alpha=.08)
b.set_xlim(X[N-9],X[-1]+.03)
for offset,key,label in ((-.19,"trend_rmse","Trend"),(.19,"forecast_signal_rmse","Forecast")):
    e.bar(np.arange(5)+offset,[row[key] for row in per_d],width=.36,label=label,
          color=palette[4 if offset<0 else 5])
e.set_xticks(range(5))
a.set(title="(a) CV-selected trends",xlabel="$x$",ylabel="Value")
b.set(title="(b) Eight-step extrapolation",xlabel="$x$",ylabel="Value")
c.set(title="(c) CV profiles by order",xlabel="Normalized smoothness $S$",ylabel="CV RMSE",xlim=(0,1))
e.set(title="(d) Recovery and extrapolation error",xlabel="Difference order $d$",ylabel="RMSE")
a.legend(ncol=2,frameon=False,loc="lower left",fontsize=7)
e.legend(frameon=False)
for ax in axes.flat:
    ax.grid(alpha=.16,linewidth=.5); ax.set_axisbelow(True)
for ext in ("pdf","svg","png"):
    af.save_figure(fig,OUT/f"order_forecast.{ext}",dpi=240 if ext=="png" else 160)
    assert (OUT/f"order_forecast.{ext}").stat().st_size>500
plt.close(fig)

def texnum(v, digits=4):
    if np.isinf(v): return r"$\infty$"
    if v==0: return r"$0^+$"
    if v<.001 or v>=10000:
        mant,ex=f"{v:.3e}".split("e")
        return "$"+mant+r"\times10^{"+str(int(ex))+"}$"
    return f"{v:.{digits}g}"

def texrow(label,row):
    return " & ".join([label,str(row["order"]),f'{row["smoothness"]:.5f}',
        texnum(row["penalty"]),f'{row["cv_rmse"]:.4f}',
        f'{row["trend_rmse"]:.4f}',f'{row["forecast_signal_rmse"]:.4f}'])+r"\\"

labels={"CV":"CV (joint)","GCV":"GCV","AICc":r"$\mathrm{AICc}_{\RSS}$",
        "BIC_local":r"$\mathrm{BIC}_{\RSS}$ (local)","SURE":"SURE","Oracle":"Realized oracle"}
bic_limit=next(row for row in rows if row["criterion"]=="BIC_limit")
limit_row=r"$\mathrm{BIC}_{\RSS}$ (limit) & all & 0 & $0^+$ & -- & "+f'{bic_limit["trend_rmse"]:.4f} & {bic_limit["forecast_signal_rmse"]:.4f}'+r"\\"
table=[r"\begin{table*}[t]",r"\centering\small",
 r"\caption{Order and smoothness selection on the original noisy-sine realization. Forecast RMSE uses the eight held-out latent signal values, not the tuning data. CV rows condition on each order; the lower panel minimizes each criterion across orders and smoothness. The order-zero CV/GCV objective is flat, with the interpolation right limit used as a tie convention. Residual BIC has no unrestricted minimizer; its local row is descriptive only and its limit has order-dependent CV scores. SURE uses known noise variance and the oracle uses the true training signal.}",
 r"\label{tab:selector-comparison}",r"\begin{tabular}{@{}lrrrrrr@{}}",r"\toprule",
 r"Selector & $d$ & $S$ & $\lambda$ & CV RMSE & Trend RMSE & Forecast RMSE\\",
 r"\midrule",r"\multicolumn{7}{l}{\emph{Conditional CV by difference order}}\\",
 *[texrow("CV",row) for row in per_d],r"\midrule",
 r"\multicolumn{7}{l}{\emph{Joint order and smoothness selection}}\\",
 *[texrow(labels[k],row) for k,row in joint.items()],limit_row,
 r"\bottomrule",r"\end{tabular}",r"\end{table*}"]
(OUT/"selection_table.tex").write_text("\n".join(table)+"\n",encoding="utf-8")
winner=joint["CV"]
best_forecast=min(per_d,key=lambda row:row["forecast_signal_rmse"])
(OUT/"findings.tex").write_text(
 "Among the five orders, joint CV selects $d={order}$, $S={smoothness:.5f}$, "
 "with CV RMSE {cv_rmse:.4f}. ".format(**winner)
 + "The smallest held-out signal forecast RMSE among the five CV-selected fits is "
 "{forecast_signal_rmse:.4f} for $d={order}$. ".format(**best_forecast)
 + "The latter is an evaluation result, not an order-selection rule. "
 "The selected realization and single forecast origin do not establish an expected-risk ranking.\n",encoding="utf-8")

def clean(v):
    if isinstance(v,float) and not np.isfinite(v): return "inf" if v>0 else "-inf"
    if isinstance(v,dict): return {k:clean(x) for k,x in v.items()}
    if isinstance(v,list): return [clean(x) for x in v]
    return v

manifest=clean(dict(experiment="experiment001",source_sha=os.getenv("GITHUB_SHA","local"),
 runner=os.getenv("RUNNER_NAME","local"),numpy=np.__version__,scipy=scipy.__version__,
 awesomefigures=getattr(af,"__version__","unknown"),matplotlib=matplotlib.__version__,
 font=Path(font).name,seed=32,n=N,horizon=H,window=WINDOW,orders=list(range(5)),
 grid=[-25,35,6001],mu=0,noise_sd=SIGMA,forecast_method="local_linear",
 conditional_cv=per_d,joint=joint,files={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
 for f in OUT.iterdir() if f.is_file() and f.name!="manifest.json"}))
(OUT/"manifest.json").write_text(json.dumps(manifest,indent=2,allow_nan=False)+"\n",encoding="utf-8")
print(json.dumps(clean(dict(conditional_cv=per_d,joint=joint)),indent=2,allow_nan=False))
