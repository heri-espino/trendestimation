# CSDA Part II — weighted fidelity

Part I citation is an immutable working manuscript, not a published paper. Preserve old weighted draft and Part I. Run `python experiments/run.py` in existing trendestimation Conda environment (NumPy, SciPy, Matplotlib, AwesomeFigures). Paper-local weighted.py is not a public package API. Experiment001: direct systems, 288 explicit deletion refits, nonzero mu, inverse, scaling, risk identities, predetermined heterogeneous peak example. Experiment002: 2 signals x 2 noise profiles x 100 paired seeds x 4 policies x 8 criteria = 12,800 selections; 12 independent calibration replicates, 0.15 variance shrinkage, d=2, mu=0. Full seed-level CSV and bootstrap contrasts. Known covariance and oracle information explicitly separated; no benchmark or forecasts. Reconstruct calibration samples using SeedSequence([20261209,signal_index,noise_index,seed]). PC08 compile-only builds must use frozen outputs and archive the source-matched PDF. Review before journal submission.

Experiment003 reuses Experiment002 immutable output; never rerun Experiment002 merely to compile Part II. Read experiment003/README.md. The mainline merge conflict was resolved with a two-parent merge commit. The source-matched compile-only PC08 build passed in run #48442721438; repository CI on the final documentation commit must pass before merging PR #169. Never rerun Experiment002 or Experiment003 merely to compile Part II.


Integration handoff (2026-12-10): PR #169's merge conflict is resolved with a
proper two-parent merge commit preserving main as first parent and the Part II
branch as second parent. PCAG103A-08 compile-only run #48442721438 passed from
source c05af1f1df06a3c51fa9a52c9c7412567f604171 (7 pages; SHA-256
3603DA04BC2AE7D3CF3D2B7775FE0E6CDA209993B37358EC6D6845126973BA7B). The Part II
experiment workflows are manual-dispatch only; use the dedicated compile-only
workflow for source and end-matter changes. Never rerun frozen experiments for
manuscript compilation.
