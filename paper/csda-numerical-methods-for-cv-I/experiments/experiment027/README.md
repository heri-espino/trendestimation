# Experiment027 — extend matched benchmark to n=1024,2048,4096

Author-requested extension of Experiment026. Preserve all 4,650 previous searches and their exact numerical outputs. Run the same five methods, CV/GCV/SURE, d=3, M=100/400, Gaussian SD .5, seeds 0–30, same beta-mixture signal, empirical mean of differences, one BLAS thread, same rotated backend order, no tolerance-based acceptance gate. New sample sizes only: 2,790 scheduled searches, 697,500 scheduled scores. Combined: 7,440 searches, 1,860,000 scores. Never infer completion before measured.

Each (n,criterion,M) is an independent serial shard of 155 searches on PCAG103A-08. A completed seed is checkpointed locally, each completed shard is pushed to its own immutable results branch, and artifacts are uploaded even on failure where possible. The 18 jobs run sequentially (matrix max-parallel 1, fail-fast false). The naive dense inversion may be expensive; no algorithm substitution, no reuse of factorizations, no parallel timing, no extra cutoffs. Numerical exceptions and nonfinite results are archived, not treated as valid timings. Large-size Gram can lose positive eigenvalues at floating-point precision. Timeouts are workflow resource limits, not numerical failure criteria. Shards use separate mapping preparation, excluded from timed searches; verify same grid to relative tolerance 1e-12 across criteria. Combined renderer independently checks previous and new hashes, candidate minima, series equality, fit RMSE, seed coverage and counts. Report median, quartiles, maximum discrepancies and genuine completion counts. Preserve main figure linear full range with additional log-scale versions archived to retain readability; retain previous small-size figures. Table values in ms with compact scientific notation for large values. Distinct timing sessions are disclosed; hardware/software manifests recorded separately.

Reproduce each shard from repo root:
    python paper/csda-numerical-methods-for-cv-I/experiments/experiment027/run.py --n 1024 --criterion cv --M 100

Repeat for all 18 combinations, then:
    python paper/csda-numerical-methods-for-cv-I/experiments/experiment027/render.py

Workflow aggregates only after all shard jobs succeed, compiles main manuscript and pushes scoped PR branch. Do not merge until results verified and author authorizes this extension's integration. No journal submission or library changes.
