# Experiment003 — polynomial-degree-matched extrapolation to x=7

## Purpose

Correct the order convention in the previous dashboard and shorten the illustrated sine-wave horizon to \(x=7\). The displayed index is polynomial degree \(p=0,\ldots,5\), while the Penalized Least Squares (PLS) difference order is \(q=p+1\). This is the correct mapping because, for \(\mu=0\), \(\ker(D_q)\) is the sampled polynomial space of degree at most \(q-1=p\).

The forecast is also degree-matched: \(p=0\) is constant, \(p=1\) linear, \(p=2\) quadratic, and so forth. Each local polynomial is fitted to the final eight values of the CV-selected PLS trend and anchored at the final fitted value. The local coordinate is scaled by seven sample steps to improve conditioning.

## Important distinction

The finite-smoothness CV-selected historical PLS trend is generally not itself a polynomial. The polynomial nullspace describes the constrained maximum-smoothness limit \(s=1\), not every finite-\(\lambda\) fit. The forecast continuation is explicitly polynomial of degree \(p\). The output archive includes max_smoothness_fits.csv to verify the nullspace property separately.

## Frozen design and preservation

- 64 training observations, seed 32, noise standard deviation 0.4, reference \(\mu=0\).
- The first seven held-out observations are exactly the first seven from Experiment002.
- The sine-wave horizontal axis ends at \(x=7\); the last held-out sample is \(x=70(2\pi/63)\approx6.981\).
- Polynomial degrees \(p=0,\ldots,5\) map to PLS difference orders \(q=1,\ldots,6\).
- CV, GCV, AICc, residual BIC, SURE and the training oracle use only the 64 training observations.
- The final eight fitted trend values determine the endpoint-anchored local polynomial continuation.
- No coefficient regularization is applied. The scaled coefficient norms and endpoint values are archived to assess whether shrinkage is warranted.
- Forecast observations and errors are evaluation-only and never enter selection.

Experiment001 and Experiment002 are immutable and are not rerun or overwritten.

## Reproduction

From the repository root, in the existing trendestimation Conda environment:

~~~powershell
$env:PYTHONPATH = (Join-Path $PWD "src")
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment003/run.py
conda run -n trendestimation python -m pytest paper/csda-numerical-methods-for-cv-I/experiments/experiment003/test_outputs.py -q
~~~

Requires the repository package, NumPy, SciPy, Matplotlib, AwesomeFigures 0.1.0 and STIXGeneral. The figure uses the existing elegante AwesomeFigures style, Okabe–Ito palette, and STIX text/math.

## Outputs

- series.csv: exact training and seven held-out observations.
- profiles.csv: six complete criterion profiles for each degree.
- all_order_selections.csv and refined_candidates.csv: per-degree and joint criterion selections.
- fits_forecasts.csv and forecast_curve.csv: actual fitted and degree-matched extrapolation paths.
- max_smoothness_fits.csv: constrained \(s=1\) fits for nullspace verification.
- forecast_coefficients.csv: endpoint-anchored local polynomial coefficients and norms.
- selection_table.tex and findings.tex: manuscript-ready numerical outputs.
- order_forecast.pdf, SVG and PNG: four-panel dashboard.
- manifest.json: configuration, environment, prefix checks and SHA-256 inventory.

## Interpretation and limitations

A local polynomial of degree \(p\) is a transparent continuation rule, not a consequence that the finite-\(\lambda\) PLS fit itself has degree \(p\). Higher-degree coefficients can amplify endpoint estimation error outside the training interval. Coefficient shrinkage, ridge regularization or a degree-dependent penalty is a natural next study, but is not implemented here. This is one synthetic realization and one forecast origin, not a forecast-validation campaign.


## Completed execution record

- Runner: PCAG103A-08, Windows x64.
- GitHub Actions: run 48430380052.
- Source commit: 5665898c1ddbf99b63fcedb22dc3633f4bc8aee0.
- Immutable result branch: results/csda-I-experiment003-pc08-48430380052-a1.
- Result commit: 77b6b0af1560dab96202a62c8d4ed59ba48fc878.
- Eight tests passed, including the nullspace degree and exact forecast polynomial-degree checks.
- STIXGeneral is embedded in the figure and manuscript. The source-matched PDF has 13 pages and SHA-256 2fdc5e746c4734f1027ce9cee1e64445ac9f24c1c2b8c41f765c193e2ff618a0.
- CV jointly selects p=5, q=6 at s=1 (CV RMSE 0.4189). The lowest seven-step forecast RMSE is 0.0596 at p=3; p=5 has 0.7137. The largest scaled coefficient norm is 0.9044 at p=2.
- The first 64 training observations and first seven holdout observations match Experiment002 exactly. Experiment001 and Experiment002 were not rerun or changed.


## Final experiment and manuscript provenance (2026-12-09)

The final Experiment003 run on PCAG103A-08 is [Actions #48431175153](https://github.com/heri-espino/trendestimation/actions/runs/48431175153). It passed eight mathematical/output tests and archived the actual-data AwesomeFigures assets, CSVs, table and manifest on `results/csda-I-experiment003-pc08-48431175153-a1` (source SHA `349949bd8418a92f30760a3d6ebbf674ae831543`). The corrected abstract and final 13-page Part I manuscript were compiled from frozen experiment outputs on PCAG103A-08 in [Actions #48433185260](https://github.com/heri-espino/trendestimation/actions/runs/48433185260), PDF SHA-256 `338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615`, source SHA `a772875ccd5a9353abad5fc1c1eb682d50067fdd`, result branch `results/csda-I-right-only-pc08-48433185260-a1`. PR #171 was merged into main as `c51f268afee2f8813d37e6bfdad1c872f337d0fd`. The compile-only run did not rerun the experiment.
