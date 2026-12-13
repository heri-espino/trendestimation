# Experiment016: observed-difference reference

Author request: use mu=mean(D_d y_train), not a hard-coded zero. Preserve Experiments001–015 as historical zero-reference controls; do not relabel their timings or replace immutable files.

## Reproduce
From repository root, run `python paper/csda-numerical-methods-for-cv-I/experiments/experiment016/run.py` with NumPy, SciPy and threadpoolctl. Local execution Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, one BLAS thread. The committed CSV transcribes the local execution (floating-point values can differ slightly across environments). 18 combinations of order 1–6 and penalty .02, 1, 100 checked against dense full-data and explicit deletion refits; 324 deletion solves. No PC08 timing rerun. This is a single-seed development illustration, not evidence of general statistical superiority.

## Protocol
128 points, 89 training, 39 future, seed 32, noise SD .5, linear and beta mixture. Estimate mean of order-d forward differences using training data only. For CV, preserve the original grid and re-estimate the mean in each fold using only complete stencils not touching the withheld observation. If no stencil survives, the fold is undefined (raise rather than use a hidden zero). For GCV and SURE account for the rank-one dependence of the reference on y; SURE uses known variance .25. Keep structural smoothness S_d unchanged. Log-penalty grid [-25,35] (6001 points), refine sampled minima and include limiting scores. No global certification. Reference-consistent continuation fits an endpoint-anchored degree-(d-1) correction to the last eight trend values after subtracting mu*u^d/d!, and adds this polynomial back. No holdout values enter reference estimation or selection.

## Audit
001–003: zero-reference historical continuation/selection scripts (002/003 use MU and zero spectral projection).
004–005: spectral V.T@y and banded mu=0; 005 supplies published beta stationary example.
006–007: zero-reference backend and replay of historical failures.
008–010: inherit earlier backends; 008 calls selection with mu=0, 010 explicitly passes zero to banded.
011: inherits 005; 012: standalone mapping depends only on n,d; publication benchmark inherits 010/005 and dense H@y.
013: zero-reference linear example, degree d-1 continuation.
014: inherits 012, 010 and 005.
015: inherits 012 and 014 grids, explicitly asserts mu==0 in SURE banded.
Core library fit already supports mu="data"; classical selection deliberately rejects it because deletion and divergence must be corrected. Do not silently change public library behavior or companion manuscripts.

## Findings
Linear CV/GCV/SURE select d=1, mu=.0320952; future RMSE .06280/.04856/.04656. Historical zero-reference CV/GCV selected d=2 with future RMSE .16455. Beta CV/GCV select d=1 and SURE d=2; future error is large; high-order plug-in references amplify extrapolation dramatically. These results differ in criterion and continuation, not only mu. Do not claim causal attribution to mu alone.

## Outstanding
Retain fixed-reference theorems and explicitly label original timings/nonconvexity as controls. Five corrected backends are now implemented in benchmark.py. Run `python paper/csda-numerical-methods-for-cv-I/experiments/experiment016/benchmark.py` for the completed joint-criterion 10-point pilot, or add `--full` for a 100/400-grid, three-seed joint-criterion extension. All 25 pilot searches passed fit and score parity and identical selected grid indices (maximum scaled score error 3.085e-11, maximum scaled fit error 1.351e-9). Pilot values are archived in outputs/benchmark_pilot.csv. Timings are not comparable with the historical independent-criterion PC08 timings: all three scores are computed together, the prototype forms dense differences even for banded preparation, and pilot runs are local. Rerun the separate matched 100/400-grid timing workload on PC08, verify numerical parity, regenerate figures/tables and compile the source-matched PDF before merging. Original timing ratios cannot be reused as empirical-reference timings. The corrected local illustration is complete; the full timing replacement is not.
