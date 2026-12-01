"""Experiment002: add MSE-MoM to frozen experiment001; no new draws."""
import csv, json, hashlib, sys
from pathlib import Path
from itertools import groupby
import numpy as np
from scipy.optimize import nnls
from scipy.special import expit
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"experiments"/"experiment001"))
from run import geom, GRID
OLD=ROOT/"results"/"experiment001"
OUT=ROOT/"results"/"experiment002"

def read(path):
    with path.open(newline="",encoding="utf-8") as f:
        yield from csv.DictReader(f)
def write(path, rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def table(path,header,rows):
    end="\\\\"+"\n"
    (OUT/path).write_text("\\begin{tabular}{lrrr}\n\\toprule\n"+header+end+"\\midrule\n"+"".join(" & ".join(x)+end for x in rows)+"\\bottomrule\n\\end{tabular}\n",encoding="utf-8")
def main():
    OUT.mkdir(parents=True,exist_ok=False)
    old=list(read(OLD/"selections.csv"))
    ref={v["id"]:v for v in old if v["method"]=="REML"}
    geoms={(n,d):geom(n,d) for n in (64,128) for d in (1,2,3)}
    rows=[]
    for ident,group in groupby(read(OLD/"observations.csv"),key=lambda r:r["id"]):
        v=ref[ident]; n,d=int(v["n"]),int(v["d"])
        D,U,s,V,rho,lam,w,mu,p=geoms[n,d]
        obs=list(group); assert len(obs)==n
        y=np.array([float(x["y"]) for x in obs])
        truth=np.array([float(x["truth"]) for x in obs])
        assert abs(float(v["mu"])-mu)<1e-12
        z=V.T@y-mu*(U.T@np.ones(n-d))/s
        g=U.T@(D@y-mu)
        np.testing.assert_allclose(g,s*z,atol=5e-8,rtol=1e-6)
        X=np.column_stack([rho/rho.max(),np.ones(n-d)])
        coeff,_=nnls(X,g*g)
        a,b=coeff[0]/rho.max(),coeff[1]
        assert a>=0 and b>=0 and a+b>0
        fit=y[None,:]-(w*z)@V.T
        risk_a=(d+np.sum((1-w)**2,axis=1))/n
        risk_b=np.sum(w*w/rho,axis=1)/n
        methods=[("MSE-MoM",a,b)]
        if v["model"]=="Gaussian":
            methods.append(("Known-MSE",float(v["true_observation_variance"]),float(v["true_innovation_variance"])))
        for name,aa,bb in methods:
            ratio=aa/bb if bb>0 else np.inf
            risk=aa*risk_a+bb*risk_b
            j=int(np.argmin(risk))
            # Monotonic risk implies the grid optimum must bracket the ratio.
            k=int(np.searchsorted(lam,ratio))
            assert j in {max(0,min(k,len(lam)-1)),max(0,min(k-1,len(lam)-1))}
            err=float(np.sqrt(np.mean((fit[j]-truth)**2)))
            sc=float(np.mean(expit(np.log(ratio)+np.log(rho)))) if ratio>0 else 0.
            rows.append(dict(id=ident,model=v["model"],shape=v["shape"],noise=v["noise"],n=n,d=d,method=name,
              a=float(aa),b=float(bb),continuous_lambda=float(ratio),continuous_s=sc,
              selected_lambda=float(lam[j]),selected_s=float(GRID[j]),rmse=err,
              reml_rmse=float(v["rmse"]),true_s=v["true_s"],estimated_risk=float(risk[j])))
    assert len(rows)==6000 and len({x["id"] for x in rows if x["method"]=="MSE-MoM"})==4200
    write(OUT/"selections.csv",rows)
    def regime(x):
        return "Gaussian" if x["model"]=="Gaussian" else ("IID" if x["noise"]=="iid" else "AR(1)")
    groups=["Gaussian","IID","AR(1)"]
    summary=[]
    for name in ("MSE-MoM","Known-MSE"):
      for g in groups:
        a=[x for x in rows if x["method"]==name and regime(x)==g]
        if not a: continue
        diff=np.array([x["rmse"]-x["reml_rmse"] for x in a])
        cells={}
        for x,e in zip(a,diff):cells.setdefault(x["id"].rsplit("-",1)[0],[]).append(e)
        se=np.sqrt(sum(len(v)*np.var(v,ddof=1) for v in cells.values()))/len(a)
        summary.append(dict(method=name,group=g,count=len(a),mean_rmse=float(np.mean([x["rmse"] for x in a])),
            mean_s=float(np.mean([x["selected_s"] for x in a])),paired_difference=float(diff.mean()),
            ci_low=float(diff.mean()-1.96*se),ci_high=float(diff.mean()+1.96*se),
            zero_component_rate=float(np.mean([x["a"]==0 for x in a])),
            zero_innovation_rate=float(np.mean([x["b"]==0 for x in a]))))
    write(OUT/"summary.csv",summary)
    def lookup(name,g):
        return next((x for x in summary if x["method"]==name and x["group"]==g),None)
    order=["REML","CV","GCV","AICc","BIC-grid","BIC-05","BIC-10","MSE-MoM","Known-MSE","Oracle"]
    body=[]
    for name in order:
        cells=[]
        for g in groups:
            if name in ("MSE-MoM","Known-MSE"):
                x=lookup(name,g);cells.append(f"{x['mean_rmse']:.4f}" if x else "--")
            else:
                a=[float(x["rmse"]) for x in old if x["method"]==name and regime(x)==g]
                cells.append(f"{np.mean(a):.4f}")
        body.append([name,*cells])
    table("risk_table.tex","Method & Gaussian & IID & AR(1)",body)
    table("paired_table.tex","Regime & Difference & Lower & Upper",
      [[g,*[f"{lookup('MSE-MoM',g)[k]:.4f}" for k in ("paired_difference","ci_low","ci_high")]] for g in groups])
    s=[lookup("MSE-MoM",g) for g in groups]
    means=", ".join(f"{x['mean_rmse']:.4f}" for x in s)
    differences=", ".join(f"{x['paired_difference']:+.4f}" for x in s)
    lower=", ".join(f"{100*x['zero_component_rate']:.1f}\\%" for x in s)
    upper=", ".join(f"{100*x['zero_innovation_rate']:.1f}\\%" for x in s)
    (OUT/"findings.tex").write_text("The MSE-MoM mean RMSE values are "+means+
      " in the Gaussian, deterministic IID and deterministic AR(1) regimes, respectively. "
      "The paired mean differences relative to REML are "+differences+
      " (positive favors REML). The respective frequencies of a zero observation-variance estimate are "+lower+
      "; those of a zero innovation-variance estimate are "+upper+
      ". The known-component benchmark targets population risk, not the realized oracle. "
      "Boundary estimates reflect the constrained moment fit and must not be confused with residual-BIC divergence.\n",encoding="utf-8")
    # Hash frozen data; include reproducibility and version information.
    (OUT/"provenance.json").write_text(json.dumps(dict(input_sha256={name:hashlib.sha256((OLD/name).read_bytes()).hexdigest()
      for name in ("selections.csv","observations.csv")},n_series=4200,rows=len(rows),numpy=np.__version__,
      design="Frozen Experiment001; no new random observations; positive common grid"),indent=2)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
