"""Experiment001: matched statistical selection; run from any directory.
No timing benchmarks. Requires numpy, scipy, matplotlib.
Output to a NEW directory. All observations and candidate selections preserved.
"""
import argparse, csv, json, platform, hashlib
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import brentq
from scipy.special import expit, binom
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METHODS=("REML","CV","GCV","AICc","BIC-grid","BIC-05","BIC-10","REML-closed","Oracle")
SD=.30
SEEDS=100
GRID=np.unique(np.r_[np.arange(1,200)/200, .997,.999,.9995,.9999,.99999,1-1e-6,1.])
def geom(n,d):
    D=np.diff(np.eye(n),n=d,axis=0)
    U,s,Vt=np.linalg.svd(D,full_matrices=False)
    V=Vt.T
    rho=s*s
    logs=np.log(rho)
    def inverse(s):
        if s==1: return np.inf
        l=np.log(s)-np.log1p(-s)
        return np.exp(brentq(lambda t: (np.mean(expit(t+logs))-s)
                     if s<=.5 else ((1-s)-np.mean(expit(-t-logs))),
                     l-logs.max()-1,l-logs.min()+1,xtol=1e-12))
    lam=np.array([inverse(x) for x in GRID])
    w=expit(np.log(lam)[:,None]+logs)
    np.testing.assert_allclose(w.mean(1),GRID,atol=3e-13,rtol=0)
    mu=.5/float(binom(n-1,d))
    p=mu*binom(np.arange(n),d)
    return D,U,s,V,rho,lam,w,mu,p
def write(path,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
def finite(x):
    return float(x) if np.isfinite(x) else ("inf" if x>0 else "-inf")
def profile(w,z):
    return w @ (z*z)
def main(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=[]; obs=[]; checks=[]; sample=None
    for n in (64,128):
      for d in (1,2,3):
        D,U,s,V,rho,lam,w,mu,p=geom(n,d)
        r=n-d
        # A common fixed polynomial component is in the nullspace.
        baseline=p+.2
        h=V**2@w.T
        edf=n-r*GRID
        for mode,shape,noise,st in [
            ("Gaussian","innovation","iid",a) for a in (.25,.75,.95)
        ]+[("Deterministic",shape,noise,None) for shape in ("smooth","kink")
            for noise in ("iid","ar1")]:
          cell=f"{n}-{d}-{mode}-{shape}-{noise}-{st}"
          cellid=len(checks)
          rng=np.random.default_rng(np.random.SeedSequence([20261201,n,d,cellid]))
          if mode=="Gaussian":
            k=np.where(np.isclose(GRID,st,atol=1e-12,rtol=0))[0][0]
            true_lam=lam[k]; su=SD/np.sqrt(true_lam)
            u=su*rng.normal(size=(r,SEEDS))
            truth=baseline[:,None]+V@((U.T@u)/s[:,None])
            np.testing.assert_allclose(D@truth-mu,u,atol=2e-8,rtol=2e-7)
          else:
            t=np.linspace(0,1,n)
            f=.5*t+.4*np.sin(2*np.pi*t)+.15*np.cos(4*np.pi*t) if shape=="smooth" else .4*t+.8*np.maximum(t-.52,0)-.2*np.maximum(t-.82,0)
            truth=np.repeat((baseline+f)[:,None],SEEDS,axis=1)
            true_lam=None;su=None
          eps=rng.normal(size=(n,SEEDS))
          if noise=="ar1":
            for i in range(1,n):eps[i]=.65*eps[i-1]+np.sqrt(1-.65**2)*eps[i]
          y=truth+SD*eps
          z=V.T@y-mu*((U.T@np.ones(r))/s)[:,None]
          # m x r x replicate. Candidate and realization matched.
          wz=w[:,:,None]*z[None,:,:]
          residual=np.einsum("nr,mrk->mnk",V,wz,optimize=True)
          fit=y[None,:,:]-residual
          mse=np.mean((fit-truth[None,:,:])**2,axis=1)
          rss=np.sum(wz*wz,axis=1)
          cv=np.mean((residual/h.T[:,:,None])**2,axis=1)
          gcv=n*rss/(r*GRID[:,None])**2
          log_rss=np.log(rss/n)
          bic=log_rss+edf[:,None]*np.log(n)/n
          aicc=np.full_like(bic,np.inf)
          ok=r*GRID>2
          aicc[ok]=log_rss[ok]+((2*edf[ok]+1)/(r*GRID[ok]-2))[:,None]
          J=profile(w,z)
          reml=r*np.log(J/r)-np.log(w).sum(1)[:,None]
          reml0=r*np.log((rho@(z*z))/r)-np.log(rho).sum()
          scores=[reml,cv,gcv,aicc,bic,np.where(GRID[:,None]>=.05,bic,np.inf),
                  np.where(GRID[:,None]>=.10,bic,np.inf),
                  np.vstack([reml0,reml]),mse]
          # Independent direct covariance and deletion check on first replicate,
          # fixed interior grid point, one series per cell.
          j=int(np.argmin(abs(GRID-.75)))
          L=lam[j];A=np.eye(n)+L*(D.T@D)
          yd=y[:,0];b=yd+L*mu*D.T@np.ones(r)
          direct=np.linalg.solve(A,b)
          np.testing.assert_allclose(direct,fit[j,:,0],atol=2e-7,rtol=1e-7)
          q=D@yd-mu; B=D@D.T; K=np.eye(r)+L*B
          F=np.linalg.slogdet(K)[1]+r*np.log(q@np.linalg.solve(K,q)/r)-np.linalg.slogdet(B)[1]
          np.testing.assert_allclose(F,reml[j,0],atol=2e-6,rtol=1e-8)
          # Actual deletion solves on a fixed subset of cells (all geometries).
          direct_cv=None
          if mode=="Gaussian" and st==.75:
            err=[]
            for i in range(n):
              mask=np.ones(n);mask[i]=0
              fdel=np.linalg.solve(np.diag(mask)+L*D.T@D,mask*yd+L*mu*D.T@np.ones(r))
              err.append(yd[i]-fdel[i])
            direct_cv=float(np.mean(np.square(err)))
            np.testing.assert_allclose(direct_cv,cv[j,0],atol=1e-6,rtol=1e-6)
          checks.append(dict(cell=cell,fit_error=float(np.max(abs(direct-fit[j,:,0]))),
            likelihood_error=float(abs(F-reml[j,0])),direct_cv=direct_cv))
          selected={m:np.argmin(sc,axis=0) for m,sc in zip(METHODS,scores)}
          if mode=="Deterministic" and shape=="smooth" and noise=="iid" and n==64 and d==2:
            sample=dict(x=np.linspace(0,1,n),y=yd,truth=truth[:,0],
                fits={m:fit[selected[m][0],:,0] for m in METHODS[:7]},
                rows=[],curves={m:sc[:,0] for m,sc in zip(METHODS[:5],scores[:5])})
          for k in range(SEEDS):
            ident=f"{cell}-{k}"
            oracle_rmse=float(np.sqrt(np.min(mse[:,k])))
            noise_rmse=float(np.sqrt(np.mean((y[:,k]-truth[:,k])**2)))
            for i in range(n):
              obs.append(dict(id=ident,index=i+1,truth=float(truth[i,k]),y=float(y[i,k])))
            for m in METHODS:
              jj=int(selected[m][k])
              closed=m=="REML-closed"
              j=jj-1 if closed else jj
              if j<0:
                S=0.;L=0.;risk=noise_rmse
                ve=0.;vu=float(rho@(z[:,k]**2)/r)
              else:
                S=float(GRID[j]);L=lam[j];risk=float(np.sqrt(mse[j,k]))
                ve=float(J[j,k]/r)
                vu=0. if np.isinf(L) else float(ve/L)
              row=dict(id=ident,n=n,d=d,model=mode,shape=shape,noise=noise,rep=k,mu=mu,
                method=m,true_s=st,true_lambda=true_lam,true_observation_variance=SD**2,
                true_innovation_variance=None if su is None else su**2,
                selected_s=S,selected_lambda=finite(L),rmse=risk,oracle_rmse=oracle_rmse,
                observation_rmse=noise_rmse,profile_observation_variance=ve,profile_innovation_variance=vu)
              rows.append(row)
              if sample is not None and n==64 and d==2 and mode=="Deterministic" and shape=="smooth" and noise=="iid" and k==0:
                sample["rows"].append(row)
          print("Completed",cell,flush=True)
    assert len(checks)==42 and len(rows)==4200*len(METHODS)
    write(out/"selections.csv",rows);write(out/"observations.csv",obs);write(out/"identity_checks.csv",checks)
    assert sample is not None
    write(out/"example_selections.csv",sample["rows"])
    np.savetxt(out/"example_series.csv",np.column_stack([sample["x"],sample["truth"],sample["y"]]+list(sample["fits"].values())),delimiter=",",header="x,truth,y,"+",".join(sample["fits"]),comments="")
    def summary(sub):
      ref={v["id"]:v for v in sub if v["method"]=="REML"}
      result=[]
      for m in METHODS:
        a=[v for v in sub if v["method"]==m]
        err=np.array([v["rmse"] for v in a]);s=np.array([v["selected_s"] for v in a])
        diff=np.array([v["rmse"]-ref[v["id"]]["rmse"] for v in a])
        # independent replicates within fixed design cells; stratified Monte Carlo variance.
        cells={}
        for v,z0 in zip(a,diff):cells.setdefault(v["id"].rsplit("-",1)[0],[]).append(z0)
        se=np.sqrt(sum(len(z0)*np.var(z0,ddof=1) for z0 in cells.values()))/len(a)
        result.append(dict(method=m,count=len(a),mean_rmse=float(err.mean()),mean_s=float(s.mean()),
              median_s=float(np.median(s)),mean_regret=float(np.mean([v["rmse"]-v["oracle_rmse"] for v in a])),
              paired_difference=float(diff.mean()),mc_se=float(se),ci_low=float(diff.mean()-1.96*se),
              ci_high=float(diff.mean()+1.96*se),lower_grid_rate=float(np.mean(s==GRID[0])),
              zero_rate=float(np.mean(s==0)),upper_rate=float(np.mean(s==1))))
      return result
    groups={"Gaussian":[v for v in rows if v["model"]=="Gaussian"],
            "Det-iid":[v for v in rows if v["model"]=="Deterministic" and v["noise"]=="iid"],
            "Det-ar1":[v for v in rows if v["model"]=="Deterministic" and v["noise"]=="ar1"]}
    summaries={g:summary(a) for g,a in groups.items()}
    write(out/"group_summary.csv",[dict(group=g,**v) for g,a in summaries.items() for v in a])
    percell=[]
    for g in sorted(set(v["id"].rsplit("-",1)[0] for v in rows)):
      percell.extend(dict(cell=g,**a) for a in summary([v for v in rows if v["id"].rsplit("-",1)[0]==g]))
    write(out/"cell_summary.csv",percell)
    recover=[]
    for st in (.25,.75,.95):
      for m in METHODS[:8]:
        a=[v for v in groups["Gaussian"] if v["true_s"]==st and v["method"]==m]
        s=np.array([v["selected_s"] for v in a])
        lr=[np.log(float(v["selected_lambda"])/v["true_lambda"]) for v in a if v["selected_lambda"] not in ("inf",0.)]
        recover.append(dict(true_s=st,method=m,count=len(a),mean_s=float(s.mean()),
             s_bias=float(np.mean(s-st)),s_rmse=float(np.sqrt(np.mean((s-st)**2))),
             finite_positive_count=len(lr),median_abs_log_ratio=float(np.median(np.abs(lr))) if lr else None,
             median_obs_var_ratio=float(np.median([v["profile_observation_variance"]/v["true_observation_variance"] for v in a])),
             median_innovation_var_ratio=float(np.median([v["profile_innovation_variance"]/v["true_innovation_variance"] for v in a]))))
    write(out/"variance_recovery.csv",recover)
    # Paper tables are generated from actual data, never transcribed.
    bs=chr(92); eol=bs*2+"\n"
    def table(path,header,body,cols):
      (out/path).write_text(bs+"begin{tabular}{"+cols+"}\n"+bs+"toprule\n"+header+eol+bs+"midrule\n"+"".join(body)+bs+"bottomrule\n"+bs+"end{tabular}\n",encoding="utf-8")
    main_methods=METHODS[:7]+("Oracle",)
    table("risk_table.tex","Method & Gaussian & IID signal & AR(1) signal",
        [m+" & "+" & ".join(f"{next(v for v in summaries[g] if v['method']==m)['mean_rmse']:.4f}" for g in groups)+eol for m in main_methods],"lrrr")
    table("smoothness_table.tex","Method & Gaussian & IID signal & AR(1) signal",
        [m+" & "+" & ".join(f"{next(v for v in summaries[g] if v['method']==m)['mean_s']:.3f}" for g in groups)+eol for m in main_methods],"lrrr")
    table("example_table.tex","Method & $S$ & $"+bs+"lambda$ & RMSE",
        [v["method"]+" & "+f"{v['selected_s']:.4f}"+" & "+(f"{float(v['selected_lambda']):.3g}" if v["selected_lambda"]!="inf" else "$"+bs+"infty$")+" & "+f"{v['rmse']:.4f}"+eol for v in sample["rows"] if v["method"] in main_methods],"lrrr")
    table("recovery_table.tex","True $S$ & Method & Bias in $S$ & RMSE($S$)",
        [f"{v['true_s']:.2f} & {v['method']} & {v['s_bias']:.3f} & {v['s_rmse']:.3f}"+eol for v in recover if v["method"] in ("REML","CV","GCV","AICc")],"rlrr")
    table("variance_table.tex","True $S$ & Obs. ratio & Innov. ratio & Med. $|"+bs+"log"+bs+"lambda/"+bs+"lambda_0|$",
        [f"{v['true_s']:.2f} & {v['median_obs_var_ratio']:.3f} & {v['median_innovation_var_ratio']:.3f} & {v['median_abs_log_ratio']:.3f}"+eol for v in recover if v["method"]=="REML"],"rrrr")
    table("paired_table.tex","Group & Method & Diff. & 95"+bs+"% MC interval",
        [g+" & "+v["method"]+f" & {v['paired_difference']:.4f} & [{v['ci_low']:.4f}, {v['ci_high']:.4f}]"+eol for g,a in summaries.items() for v in a if v["method"] in ("CV","GCV","AICc","BIC-05")],"llrr")
    table("boundary_table.tex","Group & BIC-grid & BIC-05 & BIC-10 & REML $S=0$",
        [g+" & "+" & ".join(f"{np.mean([v['selected_s']==lo for v in groups[g] if v['method']==m]):.3f}" for m,lo in [("BIC-grid",.005),("BIC-05",.05),("BIC-10",.1),("REML-closed",0.)])+eol for g in groups],"lrrrr")
    # Automatically report actual best mean per group; not a superiority claim.
    lines=[]
    for g,a in summaries.items():
      eligible=[v for v in a if v["method"] in METHODS[:7]]
      b=min(eligible,key=lambda v:v["mean_rmse"]); rr=next(v for v in a if v["method"]=="REML")
      name={"Gaussian":"Gaussian-model","Det-iid":"deterministic-IID","Det-ar1":"deterministic-AR(1)"}[g]
      lines.append(f"In the {name} stratum, the smallest mean RMSE among the seven primary selectors is attained by {b['method']} ({b['mean_rmse']:.4f}), versus {rr['mean_rmse']:.4f} for REML.")
    (out/"findings.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
    # Illustrative and statistical figures (vector PDF, matching compact CAS layout).
    plt.rcParams.update({"font.size":8,"axes.spines.top":False,"axes.spines.right":False,
        "pdf.fonttype":42,"ps.fonttype":42,"axes.grid":True,"grid.alpha":.16})
    colors=["#0072B2","#D55E00","#009E73","#CC79A7","#666666","#E69F00","#56B4E9"]
    fig,ax=plt.subplots(1,2,figsize=(7.1,3.1),layout="constrained")
    ax[0].scatter(sample["x"],sample["y"],s=9,c="#b0b0b0",label="Observations")
    ax[0].plot(sample["x"],sample["truth"],"k--",lw=1.4,label="True trend")
    for m,c in zip(METHODS[:5],colors):
      ax[0].plot(sample["x"],sample["fits"][m],color=c,lw=1,label=m)
      v=sample["curves"][m]; good=np.isfinite(v)
      vv=v[good]; norm=(vv-vv.min())/(vv.max()-vv.min())
      ax[1].plot(GRID[good],norm,label=m,color=c,lw=1)
    ax[0].set(xlabel="Time",ylabel="Value",title="(a) Matched fitted trends")
    ax[1].set(xlabel="Normalized smoothness",ylabel="Within-criterion scaled score",title="(b) Selection profiles")
    ax[0].legend(ncol=2,fontsize=6.5,frameon=False)
    ax[1].legend(fontsize=6.5,frameon=False)
    fig.savefig(out/"example.pdf");fig.savefig(out/"example.png",dpi=220);plt.close(fig)
    fig,axs=plt.subplots(1,3,figsize=(7.1,2.7),layout="constrained")
    for ax,(g,a) in zip(axs,groups.items()):
      vals=[[v["selected_s"] for v in a if v["method"]==m] for m in METHODS[:7]]
      ax.boxplot(vals,showfliers=False,patch_artist=False)
      ax.set_xticks(range(1,8),METHODS[:7],rotation=65,ha="right",fontsize=7)
      ax.set_ylim(-.04,1.04);ax.set_title(g)
    axs[0].set_ylabel("Selected normalized smoothness")
    fig.savefig(out/"smoothness.pdf");fig.savefig(out/"smoothness.png",dpi=220);plt.close(fig)
    fig,axs=plt.subplots(1,3,figsize=(7.1,2.85),layout="constrained")
    for ax,(g,a) in zip(axs,summaries.items()):
      a=[v for v in a if v["method"] in METHODS[1:7]]
      ax.errorbar([v["paired_difference"] for v in a],np.arange(len(a)),
            xerr=[1.96*v["mc_se"] for v in a],fmt="o",color="#0072B2",ms=3)
      ax.axvline(0,color="black",ls="--",lw=.8)
      ax.set_yticks(range(len(a)),[v["method"] for v in a],fontsize=7)
      ax.set_title(g);ax.set_xlabel("RMSE minus REML")
    fig.savefig(out/"paired.pdf");fig.savefig(out/"paired.png",dpi=220);plt.close(fig)
    metadata=dict(series=4200,gaussian_series=1800,deterministic_series=2400,
         replicate_count=SEEDS,grid=GRID.tolist(),observation_sd=SD,groups=summaries,
         numpy=np.__version__,scipy=scipy.__version__,python=platform.python_version(),
         max_fit_error=max(v["fit_error"] for v in checks),max_likelihood_error=max(v["likelihood_error"] for v in checks),
         limitations="Fixed known mu, grid minima, selected simulation design, no forecasting claim; BIC restriction changes domain; REML-closed sensitivity permits zero observation variance.")
    metadata["sha256"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()}
    (out/"summary.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({g:[(v["method"],v["mean_rmse"],v["mean_s"]) for v in a] for g,a in summaries.items()},indent=2))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);main(ap.parse_args().out)
