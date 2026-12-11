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

Source prepared; see workflow run and generated manifest for actual completion and results.