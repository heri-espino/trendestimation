# CSDA Part II — weighted fidelity

Part I citation is an immutable working manuscript, not a published paper. Preserve old weighted draft and Part I. Run `python experiments/run.py` in existing trendestimation Conda environment (NumPy, SciPy, Matplotlib, AwesomeFigures). Paper-local weighted.py is not a public package API. Experiment001: direct systems, 288 explicit deletion refits, nonzero mu, inverse, scaling, risk identities, predetermined heterogeneous peak example. Experiment002: 2 signals x 2 noise profiles x 100 paired seeds x 4 policies x 8 criteria = 12,800 selections; 12 independent calibration replicates, 0.15 variance shrinkage, d=2, mu=0. Full seed-level CSV and bootstrap contrasts. Known covariance and oracle information explicitly separated; no benchmark or forecasts. Reconstruct calibration samples using SeedSequence([20261209,signal_index,noise_index,seed]). PC08 compile-only builds must use frozen outputs and archive the source-matched PDF. Review before journal submission.

Experiment003 reuses Experiment002 immutable output; never rerun Experiment002 merely to compile Part II. Read experiment003/README.md. The mainline merge conflict was resolved with a two-parent merge commit; run the compile-only build and CI before merging the PR. Never rerun Experiment002 or Experiment003 merely to compile Part II.


Integration handoff (2026-12-10): PR #169 is being reconciled with the current
mainline. The merge commit preserves main as first parent and the Part II branch
as second parent. The Part II experiment workflows are manual-dispatch only;
use the dedicated compile-only workflow for source and end-matter changes.
