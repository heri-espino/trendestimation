

## Completed PC08 replay and final publication (2026-12-10)

Experiment007 completed all 12 targeted 40-candidate Banded replays on PCAG103A-08 in [Actions #48673884822](https://github.com/heri-espino/trendestimation/actions/runs/48673884822), source commit 157d276ffd8d3e635df2ab46e630891e57674b92. The immutable replay CSV and manifest are archived in results/csda-I-publication-n512-pc08-48673884822-a1.

| n | Criterion | Median partial ms | Median first-score ms |
|---:|---|---:|---:|
| 256 | CV | 57.36 | 2.16 |
| 256 | GCV | 41.62 | 1.81 |
| 512 | CV | 97.25 | 4.13 |
| 512 | GCV | 71.83 | 3.39 |

The backward errors range from 1.318e-7 to 2.547e-7, exceeding the unchanged 1e-7 threshold. At n=256, the failed candidate is 40 and 39 candidates completed; at n=512, the failed candidate is 35 and 34 completed. Each criterion/seed row is retained in outputs/banded_failures40.csv.

These elapsed times include setup and all completed scores up to KKT termination. They are instrumented replay times, not original Experiment005 wall times. No full Experiment005 or Experiment006 run was repeated, and no tolerance was changed.
# Experiment007 — targeted Banded 40-grid failure-timing replay

## Purpose

Experiment005 recorded the KKT error and failure status for the Banded 40-candidate searches at $n=256,512$, but did not retain elapsed time when the exception was raised. Experiment006 replayed those cases to localize the failed candidate, but its replay CSV likewise did not preserve elapsed time.

Experiment007 replays **only those 12 failed searches** (two sample sizes, three seeds, two criteria) to recover elapsed time to KKT termination. It does not rerun the complete Experiment005 or Experiment006 design.

## Frozen protocol

- Same Experiment005 data, seeds, difference order $d=3$, and 40-point logarithmic penalty grid.
- Same Banded implementation and KKT backward-error threshold $10^{-7}$.
- Same trendestimation Conda environment and one BLAS thread.
- Same failure index and exact KKT error string are required to match the previous Experiment006 replay.
- The reported elapsed time includes Banded setup and all completed candidate evaluations up to the failed candidate.
- The failed candidate is attempted but not completed.

The measurements are **instrumented replay times**, not original Experiment005 wall times. They are labelled as partial times in every paper-facing table and figure.

## Reproduction

From the repository root on PCAG103A-08:

~~~powershell
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment007/run.py
~~~

The script verifies the Experiment005 and Experiment006 input hashes, checks that the replay reproduces the existing failure index and KKT error, and writes outputs/banded_failures40.csv plus a provenance manifest. It does not alter either frozen experiment archive.

## Next

The publication renderer consumes these measurements alongside the already-recorded Experiment006 1000-grid elapsed-to-failure times. Asterisks identify partial runtimes; the Supplement reports each elapsed time, failure index, completed count and KKT backward error.
