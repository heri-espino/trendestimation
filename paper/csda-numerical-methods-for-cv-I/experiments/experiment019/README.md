# Experiment019 — quadratic trend

Extend Experiment018 with f(x)=4x² on the same 128-point grid, matched range [0,4], seed 32, Gaussian SD .5, training 89 and holdout 39, orders 1–6, CV/GCV/SURE, empirical reference from training differences. Same eight-point anchored reference-consistent continuation. No change to historical experiments, no timing rerun. The true second difference is 8/127²; noise makes the empirical mean potentially inaccurate. A quadratic OLS fit on training data alone is a diagnostic baseline, never used for selection. Include all 18 paths and 2,304 pointwise records, 702 held-out values, original-style figure, full range and selected paths in PDF/PNG/SVG. Verify identical noise to linear archive, 18 holdout perturbation and reference-constraint checks, independent dense checks from Experiment016.

Reproduce in a clean checkout using the trendestimation environment:
`python paper/csda-numerical-methods-for-cv-I/experiments/experiment019/run.py`

One realization, not proof of general forecasting performance. The quadratic example complements rather than replaces the linear and beta-mixture archives; no merge without authorization.
