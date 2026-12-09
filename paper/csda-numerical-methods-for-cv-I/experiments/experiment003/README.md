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
