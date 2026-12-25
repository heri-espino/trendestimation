"""One independently archived Experiment028 workload; reuse Experiment026 algorithms."""
import argparse,csv,gzip,hashlib,importlib.util,json,os,platform,subprocess
from pathlib import Path
import numpy as np
import scipy
from scipy.stats import beta
from threadpoolctl import threadpool_limits,threadpool_info
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("exp026",HERE.parent/"experiment026"/"run.py")
exp=importlib.util.module_from_spec(spec);spec.loader.exec_module(exp)
NS=(4096,)
exp.METHODS=("SVD","Right","Gram","Banded")
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--n",type=int,choices=NS,required=True)
    ap.add_argument("--M",type=int,choices=exp.MS,required=True)
    ap.add_argument("--criterion",choices=exp.CRITERIA,required=True);args=ap.parse_args()
    n,M,c=args.n,args.M,args.criterion
    out=HERE/"shards"/f"n{n}-{c}-M{M}"
    out.mkdir(parents=True,exist_ok=False)
    exp.OUT=out;exp.NS=(n,);exp.MS=(M,)
    rows=[];fit_arrays={};data={}
    with threadpool_limits(limits=1):
        exp.preflight();lams=exp.grids()[n,M];pools=threadpool_info()
        x=np.linspace(0,1,n);signal=.6*beta.pdf(x,30,17)+.4*beta.pdf(x,3,11)
        data[f"signal_{n}"]=signal
        for seed in exp.SEEDS:data[f"y_{n}_{seed}"]=signal+.5*np.random.default_rng(seed).normal(size=n)
        np.savez_compressed(out/"series.npz",**data)
        fields=["n","M","seed","criterion","method","index","lambda_","score"]
        for seed in exp.SEEDS:
            y=data[f"y_{n}_{seed}"]
            shift=(seed+exp.CRITERIA.index(c)+(M==400))%len(exp.METHODS)
            order=exp.METHODS[shift:]+exp.METHODS[:shift]
            results={}
            for m in order:
                print(f"START n={n} M={M} {c} seed={seed} {m}",flush=True)
                result=exp.search(n,M,seed,c,m,lams,y);results[m]=result
                print(f"END {m} {result[0]['status']} scores={result[0]['completed']} ms={result[0]['total_ms']} error={result[0]['error']}",flush=True)
            # Complete gzip members and checkpoint after every seed; no I/O inside timed search.
            with gzip.open(out/"candidate_scores.csv.gz","wt" if seed==0 else "at",encoding="utf-8",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=fields)
                if seed==0:writer.writeheader()
                for m in exp.METHODS:
                    result=results[m];exp.compare(result,results["SVD"],signal)
                    row,v,fit=result;rows.append(row)
                    if fit is not None:fit_arrays[f"{c}_{n}_{M}_{seed}_{m}"]=fit
                    writer.writerows(dict(n=n,M=M,seed=seed,criterion=c,method=m,index=j,lambda_=lam,score=s)
                        for j,(lam,s) in enumerate(zip(lams,v),1))
            exp.write("raw_timings.csv",rows)
            np.savez_compressed(out/"selected_fits.npz",**fit_arrays)
            print(f"Checkpoint seed {seed}: {len(rows)}/124 searches",flush=True)
    assert len(rows)==124 and sum(r["planned"] for r in rows)==124*M
    manifest=dict(experiment="Experiment028",source_commit=subprocess.check_output(["git","rev-parse","HEAD"],cwd=HERE,text=True).strip(),
        runner=os.getenv("RUNNER_NAME",platform.node()),platform=platform.platform(),processor=platform.processor(),
        python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,
        n=n,M=M,criterion=c,methods=list(exp.METHODS),seeds=list(exp.SEEDS),searches=len(rows),scheduled=sum(r["planned"] for r in rows),
        completed=sum(r["completed"] for r in rows),complete_searches=sum(r["status"]=="complete" for r in rows),
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()})
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":main()
