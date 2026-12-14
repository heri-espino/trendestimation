# Experiment018 — forecast series and figures

Reproduction/presentation of Experiment016 (not a new selection protocol or new timing run). Both linear and beta-mixture signals, seed 32, 128 points, 89 training/39 held out, orders 1–6, CV/GCV/SURE, reference mean of training differences. Retain all 36 paths, 4,608 pointwise records, selected models and metrics, wide CSV for each signal, and PDF/PNG/SVG of each plot. Original-style 1+2 panel figure uses a signal-range zoom for CV paths; some high-order extrapolations leave the displayed range, so full-range symmetric-log plots and selected-model plots are also exported. The future RMSE panel is logarithmic. Verify archive parity for every model, holdout invariance by perturbing the held-out observations, and the polynomial reference constraint on forecast-only stencils. Preserve Experiment013 and 016 archives and all Experiment017 timing data.

Run from root with the trendestimation environment:
`python paper/csda-numerical-methods-for-cv-I/experiments/experiment018/run.py`

New linear forecast figure is restored to the paper; beta-mixture forecast figures remain supplementary repository results (the prior stationary-point beta figure is unchanged). No forecast claims beyond this single realization.
