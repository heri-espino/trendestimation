# Experiment009 — matched adaptive backend comparison

Experiment008 already compares 100-point grids across four backends and the native spectral CV optimizers. This follow-up answers a distinct question: can adaptive selection using Banded Cholesky compete with spectral selection when the penalty interval is identical?

## Protocol

- Same frozen beta-mixture, noise SD 0.5, d=3, seeds 101–103 and n=64,128,256,512; CV and GCV; four backends (SVD, right-only, Gram, Banded). One BLAS thread. Rotated execution order. 192 searches.
- Each search starts with 20 equally spaced log-penalties on the exact Experiment008 interval. Refine each detected three-point finite score valley, retaining all finite evaluated scores and admissible finite boundaries. This is not a global certificate.
- Compare bounded scalar Brent (derivative-free, same strategy for all backends) and safeguarded Newton. Newton uses exact spectral derivatives for SVD/right-only/Gram and explicitly labelled finite-difference derivatives for Banded; these are not identical derivative implementations. Failed Newton brackets/refinements fall back to bounded scalar minimization. Neither is the native broad-domain selector of Experiment008.
- Cache scores by log-penalty; record actual unique score attempts, completed and failed evaluations, derivative calls, first-score latency, preparation, selection and fit time. Each finite-difference probe is charged as a score evaluation. No tolerance changes. Validate every selected score and fit at its selected penalty against independently prepared SVD outside the timed region. Compare reference score with frozen 1,000-point SVD diagnostic (not a global certificate).
- Invalid evaluations are retained, not silently dropped; this adaptive diagnostic continues after rejected scores but marks any affected search as partial_domain, never a fully validated complete-domain search. A numerically valid selected fit is distinguished from complete-domain validity. Timings with an asterisk include a non-fully-valid group; do not use as validated speedups.

## Reproduce

From the repository root:

```powershell
$env:PYTHONPATH = "src"
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment009/run.py
```

The workflow verifies the existing frozen input archives, checks analytic derivatives against finite differences and existing exact scorer tests, then archives the raw/evaluation CSVs, summaries, figures and manifest on a source-matched results branch. Experiment008 and the manuscript are unchanged until this diagnostic can be reviewed. No merge authorized.

## Status

**Experiment009 completed:** [PCAG103A-08 run #48686534835](https://github.com/heri-espino/trendestimation/actions/runs/48686534835) succeeded from source faf955051fa7377e07aebd3f7c4e51e1e1ecb923. Immutable results: [archive](https://github.com/heri-espino/trendestimation/tree/results/csda-I-experiment009-pc08-48686534835-a1/paper/csda-numerical-methods-for-cv-I/experiments/experiment009/outputs), commit 2d5fd4f9111be052efc599ddf50c79b996a8c618. All 192 selected fits/scores pass same-penalty SVD parity (maximum relative fit error 2.362e-8, scaled score error 4.018e-9), but only 168 searches are fully numerically valid. All 24 Banded searches at n=256,512 have partial_domain status. Of 7746 unique score attempts, 48 fail KKT (range 1.318e-7 to 1.221e-5; threshold unchanged 1e-7). Every returned valid selected score is at least as low as its frozen 1000-point diagnostic; maximum absolute relative gap 0.00026793%. This is not global certification. Right-only bounded Brent has the lowest median elapsed time in every displayed size/criterion cell in this run. At n=512 CV: Right 40.40 ms Brent and 45.77 ms Newton; Banded 117.22 and 331.46 ms (partial-domain, not fully validated comparisons). Banded finite-difference Newton charges all score probes; spectral Newton counts derivative evaluations separately. Banded recurrence is Python, not a universal performance ranking. The paper remains at completed Experiment008; Experiment009 is archived separately pending editorial choice. No merge authorized.

