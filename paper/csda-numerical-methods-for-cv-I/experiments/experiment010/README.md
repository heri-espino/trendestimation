# Experiment010 — fixed smoothness grid and KKT sensitivity

Author-requested revision: 100 finite interior targets s_j=j/101, j=1,...,100; generate identical penalties per (n,d) from singular values only, with bracketed Brent inversion of the monotone map (not minimization of CV). Report the one-time spectrum cost, total inverse cost, recovery errors, function evaluations and individual inverse times. Shared mapping is excluded from backend timings; add it once for an end-to-end workload.

Matched settings: n=64,128,256,512; d=3 from Experiment005 pilot; seeds 101–103; fixed mu=0; beta-mixture, Gaussian SD 0.5; CV/GCV; four backends, three realizations, one BLAS thread, rotated order. Main benchmark uses strict KKT cutoff 1e-7. Banded sensitivity uses 1e-6, 1e-3, 1e-2 as well; changes only the scaled KKT residual gate, not other checks or independent SVD score/fit parity (2e-6, same selected index). The selected-inverse benchmark helper has a keyword with unchanged default. Complete but parity-failed searches are not valid. Failed times are elapsed to termination and distinct from completed searches. Record every attempted score and error. No relaxed-cutoff result is asserted valid from residual alone.

An auxiliary repeat of the 100-point logarithmic grid uses the previous endpoints and the same four backends and four Banded cutoffs. It is archived rather than adding more figures/tables to the paper. The two grids are not equal sets of penalties. 168 searches per grid, 336 total. No adaptive optimizer study; previous experiments preserved.

Run from repository root: conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment010/run.py
Use --verify-only for already archived results. The PC08 workflow compiles only main.tex. No supplement, no merge, no submission.
