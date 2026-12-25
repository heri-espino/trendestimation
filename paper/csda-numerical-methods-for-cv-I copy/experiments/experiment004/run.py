"""Small matched comparison; deliberately not a broad performance campaign."""
from __future__ import annotations

import csv
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import scipy
from scipy.linalg import svd, eigh, cho_solve_banded
from threadpoolctl import threadpool_limits, threadpool_info

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "outputs"
sys.path.insert(0, str(ROOT / "paper/benchmarks/experiment006"))
from selected_inverse import BandedTrace
from trendestimation.core import difference_matrix

METHODS = ("SVD", "Gram", "Banded")
CASES = ((64, 2), (256, 2), (256, 3), (1024, 2))
LAM = np.logspace(-2, 3, 40)
SEEDS = (101, 102, 103)
TOL = 2e-6


def prepare(n, d, y, method):
    if method == "Banded":
        return BandedTrace(n, d)
    D = difference_matrix(n, d)
    if method == "SVD":
        _, sigma, vt = svd(D, full_matrices=False, check_finite=False)
        rho, V = sigma**2, vt.T
    else:
        rho, V = eigh(D.T @ D, subset_by_index=[d, n-1], check_finite=False)
    if np.any(rho <= 0) or not np.all(np.isfinite(rho)):
        raise ArithmeticError("Nonpositive or nonfinite retained eigenvalue")
    V = np.ascontiguousarray(V)
    return rho, V, V**2, V.T @ y


def score(prep, y, lam, criterion, method):
    if method == "Banded":
        return prep.fit_stats(y, lam, 0., criterion)["score"]
    rho, V, B, z = prep
    w = lam * rho / (1 + lam * rho)
    wz = w * z
    if criterion == "cv":
        return float(np.mean(((V @ wz) / (B @ w))**2))
    return float(len(y) * (wz @ wz) / np.sum(w)**2)


def fit(prep, y, lam, method):
    if method == "Banded":
        return cho_solve_banded((prep.factor(lam), True), y, check_finite=False)
    rho, V, _, z = prep
    return y - V @ ((lam*rho/(1+lam*rho))*z)


def timed(n, d, y, method, criterion):
    start = perf_counter()
    prep = prepare(n, d, y, method)
    setup = perf_counter() - start
    start = perf_counter()
    scores = np.array([score(prep, y, lam, criterion, method) for lam in LAM])
    if not np.all(np.isfinite(scores)):
        raise ArithmeticError("Nonfinite grid score")
    best = int(np.argmin(scores))
    trend = fit(prep, y, LAM[best], method)
    grid = perf_counter() - start
    return setup, grid, best, scores, trend


def reference_check():
    n, d = 12, 2
    y = np.random.default_rng(99).normal(size=n)
    D = difference_matrix(n, d)
    Q = D.T @ D
    checks = []
    for lam in (0.02, 1., 100.):
        H = np.linalg.solve(np.eye(n) + lam*Q, np.eye(n))
        residuals = []
        for i in range(n):
            mask = np.ones(n)
            mask[i] = 0
            tau = np.linalg.solve(np.diag(mask)+lam*Q, mask*y)
            residuals.append(y[i]-tau[i])
        exact = {"cv": np.mean(np.square(residuals)),
                 "gcv": np.mean((y-H@y)**2)/(1-np.trace(H)/n)**2}
        for method in METHODS:
            obj = prepare(n, d, y, method)
            for criterion in ("cv", "gcv"):
                observed = score(obj, y, lam, criterion, method)
                np.testing.assert_allclose(observed, exact[criterion], rtol=1e-7, atol=1e-9)
                checks.append(dict(method=method, criterion=criterion, lambda_=lam,
                                   value=observed, reference=float(exact[criterion])))
            np.testing.assert_allclose(fit(obj, y, lam, method), H@y, rtol=1e-7, atol=1e-9)
    return checks


def write_csv(path, rows):
    if not rows:
        raise RuntimeError("No records")
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    rows, profiles = [], []
    with threadpool_limits(limits=1):
        checks = reference_check()
        # Warm the relevant code paths before any timed repetition.
        for method in METHODS:
            obj = prepare(16, 2, np.ones(16), method)
            for criterion in ("cv", "gcv"):
                score(obj, np.ones(16), 1., criterion, method)
        for n, d in CASES:
            for seed in SEEDS:
                y = np.sin(np.linspace(0, 2*np.pi, n)) + .4*np.random.default_rng(seed).normal(size=n)
                for criterion in ("cv", "gcv"):
                    results = {}
                    shift = (seed + (criterion == "gcv")) % len(METHODS)
                    for method in METHODS[shift:] + METHODS[:shift]:
                        try:
                            results[method] = timed(n, d, y, method, criterion)
                        except Exception as exc:
                            results[method] = str(exc)
                    # Independent comparisons are outside the timed region.
                    ref = results["SVD"]
                    for method in METHODS:
                        item = results[method]
                        row = dict(n=n,d=d,seed=seed,criterion=criterion,method=method,
                                   status="failed",setup_ms="",grid_ms="",total_ms="",
                                   best_index="",best_lambda="",best_score="",
                                   max_score_error="",fit_error="",error="")
                        if isinstance(item, str):
                            row["error"] = item
                        else:
                            prep, grid, best, scores, trend = item
                            row.update(setup_ms=1000*prep, grid_ms=1000*grid,
                                       total_ms=1000*(prep+grid), best_index=best,
                                       best_lambda=float(LAM[best]), best_score=float(scores[best]))
                            if isinstance(ref, str):
                                row["error"] = "SVD reference failed"
                            else:
                                err = np.max(np.abs(scores-ref[3])/np.maximum(1.,np.abs(ref[3])))
                                ferr = np.linalg.norm(trend-ref[4])/max(1.,np.linalg.norm(ref[4]))
                                ok = err <= TOL and ferr <= TOL and best == ref[2]
                                row.update(max_score_error=float(err),fit_error=float(ferr),
                                           status="ok" if ok else "parity_failed")
                            for k, lam in enumerate(LAM):
                                profiles.append(dict(n=n,d=d,seed=seed,criterion=criterion,
                                                     method=method,index=k,penalty=float(lam),
                                                     score=float(scores[k])))
                        rows.append(row)
        pools = threadpool_info()
    write_csv(OUT/"raw_timings.csv", rows)
    write_csv(OUT/"candidate_scores.csv", profiles)
    (OUT/"reference_checks.json").write_text(json.dumps(checks,indent=2)+"\n",encoding="utf-8")
    lines = [r"\begin{table}[t]",r"\centering\scriptsize",
             r"\caption{Median total milliseconds (preparation in parentheses), three independent series per cell. Each search scores 40 identical penalties and reconstructs the selected fit. Only parity-valid runs enter medians; $k/3$ denotes fewer than three valid runs.}",
             r"\label{tab:matched-timing}",
             r"\begin{tabular}{@{}rrlrrr@{}}",r"\toprule",
             r"$n$ & $d$ & Score & SVD & Gram & Banded\\",r"\midrule"]
    for n,d in CASES:
        for criterion in ("cv","gcv"):
            cells = [str(n),str(d),criterion.upper()]
            for method in METHODS:
                subset = [r for r in rows if (r["n"],r["d"],r["criterion"],r["method"],r["status"]) ==
                          (n,d,criterion,method,"ok")]
                k = len(subset)
                val = "--" if not k else (
                    f'{np.median([r["total_ms"] for r in subset]):.2f} '
                    f'({np.median([r["setup_ms"] for r in subset]):.2f})')
                if k < 3:
                    val += f" [{k}/3]"
                cells.append(val)
            lines.append(" & ".join(cells)+r"\\")
    lines += [r"\bottomrule",r"\end{tabular}",r"\end{table}"]
    (OUT/"benchmark_table.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
    valid = [r for r in rows if r["status"]=="ok"]
    errors = [r["max_score_error"] for r in valid]
    comparisons = []
    for criterion in ("cv","gcv"):
        for n,d in CASES:
            group = [r for r in valid if (r["n"],r["d"],r["criterion"])==(n,d,criterion)]
            med = {m:np.median([r["total_ms"] for r in group if r["method"]==m])
                   for m in METHODS if sum(r["method"]==m for r in group)==len(SEEDS)}
            if len(med)==3:
                comparisons.append((criterion,min(med,key=med.get)))
    counts = {m:sum(winner==m for _,winner in comparisons) for m in METHODS}
    findings = (f"{len(valid)} of {len(rows)} method--series searches passed the matched numerical checks. "
                f"The maximum scaled score discrepancy among passing runs was {max(errors,default=0):.2e}. "
                f"Across {len(comparisons)} fully matched geometry--criterion cells, the smallest median total "
                f"time occurred in {counts['SVD']} for SVD, {counts['Gram']} for Gram eigenanalysis, "
                f"and {counts['Banded']} for the banded implementation. "
                "These are descriptive counts for this implementation and grid, not a statistical "
                "ranking or an estimate of a universal crossover. The Gram and SVD scoring stages "
                "reuse the same arithmetic, while banded scoring pays a factorization and selected "
                "inverse per penalty. The measured banded cost includes the interpreted recurrence.")
    (OUT/"findings.tex").write_text(findings+"\n",encoding="utf-8")
    manifest = dict(source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                    platform=platform.platform(),processor=platform.processor(),python=sys.version,
                    numpy=np.__version__,scipy=scipy.__version__,threadpools=pools,
                    cases=CASES,seeds=SEEDS,penalties=LAM.tolist(),mu=0.,parity_tolerance=TOL,
                    valid=len(valid),attempted=len(rows),
                    hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in OUT.iterdir()
                            if f.is_file() and f.name!="manifest.json"})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(findings)
    if not valid:
        raise RuntimeError("No parity-valid runs")


if __name__ == "__main__":
    main()
