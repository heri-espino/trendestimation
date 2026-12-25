"""Experiment008: 100-candidate grid and CV optimizer comparison."""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,json,os,platform,subprocess,sys
from pathlib import Path
from time import perf_counter
import numpy as np,scipy
from threadpoolctl import threadpool_info,threadpool_limits
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent;OUT=HERE/"outputs"
EXP5=HERE.parent/"experiment005";EXP6=HERE.parent/"experiment006"
EXP5_OUT,EXP6_OUT=EXP5/"outputs",EXP6/"outputs"
M=100;PUBLISH_NS=(64,128,256,512);CRITERIA=("cv","gcv");METHODS=("SVD","Right","Gram","Banded")
OPTIMIZER_CASES=tuple((label,method,space) for label,method in
 (("Grid-100","grid"),("Brent","brentq"),("Newton","newton"),("Secant","secant"),
  ("Bisection","bisect"),("L-BFGS-B","lbfgsb")) for space in ("lambda","smoothness"))
sys.path.insert(0,str(EXP5))
spec=importlib.util.spec_from_file_location("csda_i_experiment006",EXP6/"run.py")
if spec is None or spec.loader is None:raise RuntimeError("Cannot load Experiment006 helpers")
exp6=importlib.util.module_from_spec(spec);sys.modules[spec.name]=exp6;spec.loader.exec_module(exp6)
old,D=exp6.old,exp6.D
sys.path.insert(0,str(ROOT/"src"))
from trendestimation import TrendSmoother,select_lambda


def read_csv(path):
    with path.open("r",newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def write_csv(path,rows):
    if not rows:raise RuntimeError(f"Empty output: {path}")
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha256(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def candidate_grid(n,m=M):return old.grid(n,D,m)


def verify_inputs():
    m5=json.loads((EXP5_OUT/"manifest.json").read_text(encoding="utf-8"))
    m6=json.loads((EXP6_OUT/"manifest.json").read_text(encoding="utf-8"))
    for name in ("raw_timings.csv","pilot.json"):
        if sha256(EXP5_OUT/name)!=m5["hashes"][name]:raise RuntimeError(f"Experiment005 hash mismatch: {name}")
    for name in ("raw_timings.csv","candidate_scores.csv"):
        if sha256(EXP6_OUT/name)!=m6["hashes"][name]:raise RuntimeError(f"Experiment006 hash mismatch: {name}")
    source=m6.get("input_hashes",{}).get("raw_timings.csv")
    if source and source!=sha256(EXP5_OUT/"raw_timings.csv"):raise RuntimeError("Experiment006 input mismatch")
    if int(m6.get("candidates",0))!=1000:raise RuntimeError("Expected frozen 1000-grid archive")
    pilot=json.loads((EXP5_OUT/"pilot.json").read_text(encoding="utf-8"))
    if int(pilot["selected_d"])!=D or D!=3:raise RuntimeError("Frozen pilot/d mismatch")
    return pilot


def load_fine_reference():
    best={}
    for r in read_csv(EXP6_OUT/"candidate_scores.csv"):
        if r["method"]!="SVD":continue
        key=(int(r["n"]),int(r["seed"]),r["criterion"]);score=float(r["score"])
        if key not in best or score<best[key]["score"]:
            best[key]={"score":score,"lambda":float(r["lambda_"]),"index":int(r["index"])}
    expected=len(old.NS)*len(old.SEEDS)*len(CRITERIA)
    if len(best)!=expected:raise RuntimeError(f"Expected {expected} fine-grid profiles; got {len(best)}")
    return best


def run_grid100():
    rows,profiles=[],[]
    for n in old.NS:
        penalties=candidate_grid(n)
        if len(penalties)!=M:raise RuntimeError(f"Expected {M} penalties at n={n}")
        for seed in old.SEEDS:
            _,_,y=old.data(n,seed)
            for criterion in CRITERIA:
                results={};shift=(seed+(criterion=="gcv"))%len(METHODS)
                order=METHODS[shift:]+METHODS[:shift]
                for method in order:results[method]=exp6.search(n,seed,criterion,method,penalties,y)
                ref_row,ref_scores,ref_fit=results["SVD"]
                ref_status=ref_row["status"]
                for method in METHODS:
                    row,scores,fitted=results[method]
                    if row["status"]=="computed":
                        if ref_status!="computed" or ref_fit is None:
                            row.update(status="reference_failed",error="SVD reference incomplete")
                        else:
                            se=float(np.max(np.abs(scores-ref_scores)/np.maximum(1.,np.abs(ref_scores))))
                            fe=float(np.linalg.norm(fitted-ref_fit)/max(1.,np.linalg.norm(ref_fit)))
                            row.update(max_score_error=se,fit_error=fe,
                              status="ok" if se<=old.TOL and fe<=old.TOL and row["best_index"]==ref_row["best_index"] else "parity_failed")
                    rows.append(row)
                    for j,value in enumerate(scores,1):
                        profiles.append({"n":n,"d":D,"seed":seed,"criterion":criterion,"method":method,
                          "index":j,"lambda_":float(penalties[j-1]),"score":float(value)})
        write_csv(OUT/"raw_timings.csv",rows);write_csv(OUT/"candidate_scores.csv",profiles)
        print(f"100-grid completed n={n}; {len(rows)} searches recorded",flush=True)
    return rows


def grid_resolution(rows,fine):
    by_key={(int(r["n"]),int(r["seed"]),r["criterion"]):r for r in rows if r["method"]=="SVD"}
    out=[]
    for key,ref in sorted(fine.items()):
        r=by_key[key]
        if r["total_ms"] in ("",None):score100=lam100=gap=relative=ratio=""
        else:
            score100=float(r["best_score"]);lam100=float(r["best_lambda"])
            gap=score100-ref["score"];relative=100*gap/max(abs(ref["score"]),np.finfo(float).tiny)
            ratio=lam100/ref["lambda"]
        out.append({"n":key[0],"seed":key[1],"criterion":key[2],"status":r["status"],
          "score100":score100,"score1000_reference":ref["score"],"score_gap":gap,
          "relative_score_gap_pct":relative,"lambda100":lam100,"lambda1000_reference":ref["lambda"],
          "lambda_ratio":ratio,"index100":r["best_index"],"index1000_reference":ref["index"]})
    write_csv(OUT/"grid_resolution.csv",out)


def optimizer_study(fine):
    rows,candidates=[],[];s_grid=np.linspace(0.,1.,M)
    for n in old.NS:
        for seed in old.SEEDS:
            _,_,y=old.data(n,seed)
            t0=perf_counter();smoother=TrendSmoother(n,D);setup_ms=1000*(perf_counter()-t0)
            lam_grid=candidate_grid(n);shift=(seed+n)%len(OPTIMIZER_CASES)
            cases=OPTIMIZER_CASES[shift:]+OPTIMIZER_CASES[:shift]
            for label,method,space in cases:
                grid=(lam_grid if space=="lambda" else s_grid) if method=="grid" else None
                start=perf_counter()
                try:
                    result=select_lambda(smoother,y,criterion="cv",mu=0.,grid=grid,
                                         method=method,search_space=space)
                    elapsed=1000*(perf_counter()-start);ref=fine[(n,seed,"cv")]
                    score=float(result.score);gap=score-ref["score"]
                    relative=100*gap/max(abs(ref["score"]),np.finfo(float).tiny)
                    ratio=float(result.lambda_)/ref["lambda"] if np.isfinite(result.lambda_) else ""
                    row={"n":n,"d":D,"seed":seed,"method":label,"method_code":method,
                      "search_space":space,"status":"ok","setup_ms":setup_ms,
                      "selection_ms":elapsed,"one_shot_ms":setup_ms+elapsed,
                      "candidate_evaluations":len(result.grid),"unique_penalties":len(np.unique(result.grid)),
                      "selected_lambda":float(result.lambda_),"selected_smoothness":float(result.smoothness),
                      "selected_score":score,"selected_cv_rmse":float(np.sqrt(max(0.,score))),
                      "reference_score_1000":ref["score"],"score_gap":gap,
                      "relative_score_gap_pct":relative,"lambda_ratio_to_1000":ratio,"error":""}
                    for j,(penalty,score_value,coordinate) in enumerate(zip(result.grid,result.scores,result.search_grid),1):
                        candidates.append({"n":n,"seed":seed,"method":label,"method_code":method,
                          "search_space":space,"candidate_index":j,"lambda_":float(penalty),
                          "search_coordinate":float(coordinate),"score":float(score_value)})
                except Exception as exc:
                    elapsed=1000*(perf_counter()-start);ref=fine[(n,seed,"cv")]
                    row={"n":n,"d":D,"seed":seed,"method":label,"method_code":method,
                      "search_space":space,"status":"failed","setup_ms":setup_ms,
                      "selection_ms":elapsed,"one_shot_ms":setup_ms+elapsed,
                      "candidate_evaluations":"","unique_penalties":"","selected_lambda":"",
                      "selected_smoothness":"","selected_score":"","selected_cv_rmse":"",
                      "reference_score_1000":ref["score"],"score_gap":"","relative_score_gap_pct":"",
                      "lambda_ratio_to_1000":"","error":str(exc)}
                rows.append(row)
        write_csv(OUT/"optimizer_raw.csv",rows)
        if candidates:write_csv(OUT/"optimizer_candidates.csv",candidates)
        print(f"Optimizer study completed n={n}; {len(rows)} selections recorded",flush=True)
    return rows


def verify_frozen_outputs():
    manifest=json.loads((OUT/"manifest.json").read_text(encoding="utf-8"))
    inputs={
      "experiment005_manifest.json":EXP5_OUT/"manifest.json",
      "experiment005_raw_timings.csv":EXP5_OUT/"raw_timings.csv",
      "experiment005_pilot.json":EXP5_OUT/"pilot.json",
      "experiment006_manifest.json":EXP6_OUT/"manifest.json",
      "experiment006_raw_timings.csv":EXP6_OUT/"raw_timings.csv",
      "experiment006_candidate_scores.csv":EXP6_OUT/"candidate_scores.csv"}
    for name,path in inputs.items():
        if manifest["input_hashes"].get(name)!=sha256(path):
            raise RuntimeError(f"Frozen Experiment008 input mismatch: {name}")
    for name in ("raw_timings.csv","candidate_scores.csv","grid_resolution.csv","optimizer_raw.csv","optimizer_candidates.csv"):
        if manifest["hashes"].get(name)!=sha256(OUT/name):
            raise RuntimeError(f"Frozen Experiment008 output mismatch: {name}")
    grid_rows=read_csv(OUT/"raw_timings.csv")
    optimizer_rows=read_csv(OUT/"optimizer_raw.csv")
    if len(grid_rows)!=144 or len(optimizer_rows)!=216:
        raise RuntimeError("Frozen Experiment008 archive has incomplete row counts")
    expected_scores=sum(int(row["completed"]) for row in grid_rows)
    if len(read_csv(OUT/"candidate_scores.csv"))!=expected_scores:
        raise RuntimeError("Frozen candidate-score archive does not match completed evaluations")
    print("Frozen Experiment008 inputs and 100-grid/optimizer records verified; no numerical rerun.",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only",action="store_true",
                        help="verify the archived Experiment008 records without rerunning numerical searches")
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    pilot=verify_inputs();fine=load_fine_reference()
    if tuple(old.NS)!=(64,128,256,512,1024,2048) or tuple(old.SEEDS)!=(101,102,103):
        raise RuntimeError("Frozen Experiment005 design mismatch")
    for n in old.NS:
        grid100=candidate_grid(n,100);grid1000=candidate_grid(n,1000)
        if len(grid100)!=100 or grid100[0]!=grid1000[0] or grid100[-1]!=grid1000[-1]:
            raise RuntimeError(f"100-grid endpoint check failed at n={n}")
    if args.verify_only:
        verify_frozen_outputs()
        return
    with threadpool_limits(limits=1):
        old.exact_checks()
        grid_rows=run_grid100();grid_resolution(grid_rows,fine)
        optimizer_rows=optimizer_study(fine)
    if len(grid_rows)!=144 or len(optimizer_rows)!=216:raise RuntimeError("Incomplete Experiment008 design")
    inputs={"experiment005_manifest.json":sha256(EXP5_OUT/"manifest.json"),
      "experiment005_raw_timings.csv":sha256(EXP5_OUT/"raw_timings.csv"),
      "experiment005_pilot.json":sha256(EXP5_OUT/"pilot.json"),
      "experiment006_manifest.json":sha256(EXP6_OUT/"manifest.json"),
      "experiment006_raw_timings.csv":sha256(EXP6_OUT/"raw_timings.csv"),
      "experiment006_candidate_scores.csv":sha256(EXP6_OUT/"candidate_scores.csv")}
    outputs=("raw_timings.csv","candidate_scores.csv","grid_resolution.csv","optimizer_raw.csv","optimizer_candidates.csv")
    manifest={"experiment":"Experiment008","purpose":"100-point grid and CV optimizer comparison",
      "source_commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
      "source_branch":os.environ.get("GITHUB_REF_NAME",""),
      "runner_name":os.environ.get("RUNNER_NAME",platform.node()),
      "platform":platform.platform(),"python":sys.version,"numpy":np.__version__,"scipy":scipy.__version__,
      "threadpools":threadpool_info(),"selected_difference_order":D,"pilot_selected_d":int(pilot["selected_d"]),
      "sample_sizes":list(old.NS),"publication_sample_sizes":list(PUBLISH_NS),"seeds":list(old.SEEDS),
      "criteria":list(CRITERIA),"backends":list(METHODS),"candidate_count":M,
      "penalty_grid":"same Experiment005/006 endpoints; 100 log-spaced finite penalties",
      "kkt_backward_error_tolerance":1e-7,"grid_searches":len(grid_rows),
      "grid_candidate_evaluations_planned":len(grid_rows)*M,"optimizer_searches":len(optimizer_rows),
      "optimizer_cases":[{"label":a,"method":b,"search_space":c} for a,b,c in OPTIMIZER_CASES],
      "optimizer_criterion":"fixed-reference ordinary CV",
      "optimizer_reference":"frozen Experiment006 SVD 1000-point grid; diagnostic only",
      "input_hashes":inputs,"hashes":{name:sha256(OUT/name) for name in outputs}}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(f"Experiment008 complete: {len(grid_rows)} grid searches; {len(optimizer_rows)} optimizer selections.",flush=True)


if __name__=="__main__":main()
