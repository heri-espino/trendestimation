# Experiment002 — extended order selection and long-horizon continuation

## Purpose

Experiment002 extends the existing Experiment001 illustration without changing or rerunning it. It adds difference order \(d=5\), extends the forecast horizon from 8 to 17 future samples (the final sample is at \(x\approx7.979\), and the plotted axis ends at \(x=8\)), and rebuilds the four-panel dashboard from actual library and criterion outputs.

## Frozen design and preservation checks

- 64 training observations; original noisy-sine realization; seed 32; noise SD 0.4; fixed reference \(\mu=0\).
- Original difference orders \(d=0,\ldots,4\) retained; new order \(d=5\) added.
- Original eight held-out observations from Experiment001 are reproduced exactly. Nine additional held-out observations extend the evaluation horizon to 17.
- All 64 training observations alone determine each CV-selected fit. Future observations are used only for evaluation and display.
- Same local-linear continuation for every order: OLS slope on the final eight fitted trend values, anchored at the last fitted value.
- Same 6001-point log-penalty scan on [-25,35], bounded refinement of detected valleys and explicit endpoint conventions.
- No forecast errors enter smoothing or difference-order selection. One fixed synthetic realization is illustrative, not a rolling-origin forecast validation study.

The script asserts numerical agreement with Experiment001 for every existing order's CV selection and for its first eight forecast values. Experiment001 files are read-only.

## Reproduction

From the repository root, in the existing trendestimation Conda environment:

~~~powershell
$env:PYTHONPATH = (Join-Path $PWD "src")
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment002/run.py
conda run -n trendestimation python -m pytest paper/csda-numerical-methods-for-cv-I/experiments/experiment002/test_outputs.py -q
~~~

Requires NumPy, SciPy, Matplotlib, AwesomeFigures 0.1.0 and STIXGeneral. The renderer uses the repository's elegante AwesomeFigures style, Okabe–Ito palette and STIX text/math. It saves PDF/SVG/PNG and all plotting source data.

## Outputs

- series.csv: exact training and 17-step held-out series.
- profiles.csv: six complete CV/GCV/AICc/BIC/SURE/oracle profiles.
- all_order_selections.csv and refined_candidates.csv: selected and refined criterion candidates.
- fits_forecasts.csv and forecast_curve.csv: all fitted/forecast paths and the exact continuous curves shown.
- forecast_coefficients.csv: endpoint anchor and OLS continuation slope by order, with 8- and 17-step forecast errors.
- selection_table.tex and findings.tex: manuscript-ready table and generated numerical findings.
- order_forecast.pdf, SVG and PNG: four-panel dashboard.
- manifest.json: configuration, environment, parity assertions and SHA-256 inventory.

## Interpretation and limitations

The local-linear continuation is separate from the PLS estimator. A large estimated endpoint slope can accumulate substantial error over a long horizon. The figure therefore motivates, but does not implement, regularization or shrinkage of continuation coefficients (particularly the slope). This is a single known-signal simulation; it does not establish expected forecast risk or a general preference for any order. The original Experiment001 data and outputs are preserved.


## Completed execution record

- Successful runner: PCAG103A-08, Windows x64.
- GitHub Actions: run 48423092653.
- Source commit: a4fb39d9f593da9b8563c5237dccde592c856d43.
- Results branch: results/csda-I-experiment002-pc08-48423092653-a1.
- Validation: seven output tests passed; the figure PDF embeds STIXGeneral.
- CV jointly selects d=5 at S=0.9828968 (CV RMSE 0.42110). Largest absolute continuation slope: 0.09846 at d=3. Forecast RMSE at 17 steps: d=0 0.2071, d=1 0.4896, d=2 0.2453, d=3 0.3134, d=4 0.2271, d=5 0.1589.
- The 8-to-17-step error increase is nonmonotone in d. Regularization of the local-linear continuation slope is a proposed next study, not a result of this experiment.
