# Experiment026 — matched 31-seed benchmark without acceptance cutoffs

Author requested full rerun of the current beta-mixture timing study: n=32,64,128,256,512; d=3; M=100,400; NumPy default_rng seeds 0 through 30; f=.6 Beta(30,17)+.4 Beta(3,11), noise SD .5. Identical observations per (n,seed) across five backends, three separate criteria and both grids. Seeds reused across n (nested noise prefixes). 4,650 searches and 1,162,500 scheduled candidate evaluations. Single BLAS thread, sequential workloads, rotated backend order; no concurrent benchmark workers. Fresh common grid from singular values and bracketed inversion, mapping time excluded from backend measurements and archived separately.

Remove Banded per-candidate numerical residual checks and all tolerance-based parity gates from timed workload; retain genuine invalid denominators, exceptions and nonfinite output handling. Report median and quartiles for timings by cell, completed counts, continuous SVD agreement (not ground truth), selected smoothness and reference regret, actual trend RMSE against known f and SVD fit RMSE. Candidate scores and selected fit arrays archived; raw times retained. Small-instance regression tests are separate preflight checks, not benchmark acceptance gates. Prior Experiment017 and earlier archives frozen. Preserve the separate stationary-point and linear forecast illustrations.

Run from repository root in trendestimation environment:
    python paper/csda-numerical-methods-for-cv-I/experiments/experiment026/run.py
    python paper/csda-numerical-methods-for-cv-I/experiments/experiment026/render.py

Output directories must be new. PC08 workflow archives numerical results, compiles main.pdf and checks layout, fonts and references. The author authorized merge after successful validation. No journal submission or public library changes. Human visual review is distinct from automated layout validation.
