"""Known-variance SURE extension of frozen Experiment014; no CV/GCV retiming."""
from pathlib import Path
import csv, hashlib, importlib.util, json, os, platform, subprocess, sys
import numpy as np
import scipy
from scipy.linalg import cho_solve_banded
from threadpoolctl import threadpool_limits, threadpool_info

HERE=Path(__file__).resolve().parent
OUT=HERE/"outputs"
PREV=HERE.parent/"experiment014"
sys.path.insert(0,str(PREV))
from render_compact import check, NS, MS, METHODS, LABELS
spec=importlib.util.spec_from_file_location("exp012",HERE.parent/"experiment012"/"publication.py")
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
e,old=b.e,b.old
from selected_inverse import BandedTrace, selected_inverse
SIGMA2=.25
RELAXED=1e-6

class SureBanded(BandedTrace):
    def fit_stats(self,y,lam,mu,criterion,*,kkt_tolerance=1e-7):
        if criterion!="sure":
            return super().fit_stats(y,lam,mu,criterion,kkt_tolerance=kkt_tolerance)
        assert mu==0 and np.isfinite(lam) and lam>0
        L=self.factor(lam)
        tau=cho_solve_banded((L,True),y,check_finite=False)
        residual=lam*np.asarray(self.D.T@(self.D@tau)).ravel()
        back=float(np.linalg.norm(y-tau-residual)/max(1.,np.linalg.norm(y)))
        if not np.all(np.isfinite(tau)) or not np.isfinite(back) or back>kkt_tolerance:
            raise ArithmeticError(f"PLS KKT failed: backward_error={back}")
        z=selected_inverse(L);self.trace_calls+=1
        edf=float(np.sum(z[0]))
        if not self.d-1e-5<=edf<=self.n+1e-5:raise ArithmeticError("Invalid banded EDF")
        return dict(score=float((residual@residual+2*SIGMA2*edf)/self.n-SIGMA2),backward_error=back)

def prepare(n,d,y,m):
    return SureBanded(n,d) if m=="Banded" else b.prepare(n,d,y,m)

def score(p,y,lam,c,m):
    if c!="sure":return b.score(p,y,lam,c,m)
    if m=="Banded":return p.fit_stats(y,lam,0.,c)["score"]
    if m=="Naive":
        H=b.smoother(p,lam);res=y-H@y
        return float((res@res+2*SIGMA2*np.trace(H))/len(y)-SIGMA2)
    rho,V,B,z=p
    w=lam*rho/(1+lam*rho);wz=w*z
    return float((wz@wz)/len(y)+SIGMA2*(1-2*w.sum()/len(y)))

def write(name,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def verify():
    man=json.loads((OUT/"manifest.json").read_text())
    for name,h in man["hashes"].items():
        data=(OUT/name).read_bytes()
        assert h in (hashlib.sha256(data).hexdigest(),hashlib.sha256(data.replace(b"\r\n",b"\n")).hexdigest()),name
    with (OUT/"raw_timings.csv").open(newline="") as f:rows=list(csv.DictReader(f))
    assert len(rows)==180
    assert len({(r["M"],r["n"],r["seed"],r["method"],r["protocol"]) for r in rows})==180
    assert sum(int(r["planned"]) for r in rows)==45000
    assert all(r["status"]=="ok" for r in rows if r["method"]=="SVD")
    for M in MS:
        rr=[r for r in rows if int(r["M"])==M]
        assert sum(r["protocol"]=="strict" for r in rr)==75
        assert sum(r["protocol"]=="relaxed" for r in rr)==15
    print("Verified 180 SURE searches and output hashes.",flush=True)

def main():
    _,source=check()
    OUT.mkdir(exist_ok=False)
    with (PREV/"outputs"/"inverse_points.csv").open(newline="") as f:
        points=[r for r in csv.DictReader(f) if r["repeat"]=="1"]
    rows=[];traces=[];selected=[];checks=[]
    old.prepare,old.score,old.fit=prepare,score,b.fit
    with threadpool_limits(limits=1):
        old.exact_checks()
        # Independent dense solve reference at modest n for all five backends.
        _,_,y=old.data(16,101);D=old.difference_matrix(16,e.D);Q=D.T@D
        for lam in (.02,1.,100.):
            H=np.linalg.solve(np.eye(16)+lam*Q,np.eye(16));res=y-H@y
            ref=float((res@res+2*SIGMA2*np.trace(H))/len(y)-SIGMA2)
            for m in METHODS:
                v=score(prepare(16,e.D,y,m),y,lam,"sure",m)
                np.testing.assert_allclose(v,ref,rtol=1e-7,atol=1e-9)
                checks.append(dict(method=m,lambda_=lam,score=v,reference=ref,abs_error=abs(v-ref)))
        for n in NS:
            for M in MS:
                e.M=M;e.TARGET=np.arange(1,M+1,dtype=float)/(M+1)
                pp=sorted([r for r in points if int(r["n"])==n and int(r["M"])==M],key=lambda r:int(r["index"]))
                penalties=np.array([float(r["lambda_"]) for r in pp])
                assert len(penalties)==M and np.all(np.diff(penalties)>0)
                np.testing.assert_allclose([float(r["s_target"]) for r in pp],e.TARGET,atol=1e-15,rtol=0)
                for seed in e.SEEDS:
                    _,f,y=old.data(n,seed)
                    shift=(seed+2+(M==400))%len(METHODS);order=METHODS[shift:]+METHODS[:shift]
                    results={m:e.search(n,seed,"sure",m,penalties,y,"smoothness",e.STRICT) for m in order}
                    extra=e.search(n,seed,"sure","Banded",penalties,y,"smoothness",RELAXED)
                    for protocol,result in [("strict",results[m]) for m in METHODS]+[("relaxed",extra)]:
                        e.compare(result,results["SVD"]);row,_,fit,trace=result
                        rows.append(dict(M=M,protocol=protocol,**row))
                        traces.extend(dict(M=M,protocol=protocol,n=n,seed=seed,criterion="sure",method=row["method"],**t) for t in trace)
                        if row["method"]=="SVD":
                            selected.append(dict(M=M,n=n,seed=seed,s=float(e.TARGET[row["best_index"]-1]),
                                score=row["best_score"],signal_rmse=float(np.sqrt(np.mean((fit-f)**2)))))
                write("raw_timings.csv",rows);write("candidate_scores.csv",traces)
                print(f"n={n}, M={M}: {len(rows)} searches",flush=True)
        pools=threadpool_info()
    write("selected.csv",selected);write("exact_checks.csv",checks)
    assert len(rows)==180 and len(selected)==30 and len(checks)==15
    manifest=dict(experiment="Experiment015",criterion="sure",sigma2=SIGMA2,source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE,text=True).strip(),
        input_experiment="Experiment014",input_penalties_sha256=source["hashes"]["inverse_points.csv"],runner=os.environ.get("RUNNER_NAME",platform.node()),
        platform=platform.platform(),python=sys.version,numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,
        d=e.D,seeds=e.SEEDS,sample_sizes=NS,grid_sizes=MS,strict_cutoff=e.STRICT,relaxed_cutoff=RELAXED,parity_tolerance=old.TOL,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    verify()
if __name__=="__main__":
    if "--verify-only" in sys.argv:verify()
    else:main()
