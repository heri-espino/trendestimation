# Experiment012 — Naive dense-inversion baseline

Technical discussion note for the authors, 11 December 2026. Based on the frozen PCAG103A-08 execution, not the preliminary Linux pilot. No new numerical computation or manuscript changes.

## Main finding

At n=512, a complete 100-candidate CV search takes 595.08 ms using explicit dense inversion versus 46.79 ms for right-only SVD (12.7x); GCV takes 592.12 versus 38.97 ms (15.2x). The naive implementation passes all 24 searches, as do the three spectral backends. Banded passes 12/24 under the strict 1e-7 KKT cutoff; the other 12 terminate at candidate 100. Earlier Experiment010 independently validated all Banded searches under a 1e-6 cutoff. Partial timings are not complete-search timings.

For the separate inverse map, at n=512 the dense evaluator needs 7323.68 ms versus 6.62 ms for spectral evaluation, with 14.35 ms common spectral-bracket preparation reported separately. Both methods validate all 1200 smoothness targets. The ratio of displayed stage medians excluding shared preparation is 1106.3; including that setup once gives an illustrative ratio of sums of stage medians of about 350, not a measured end-to-end median.

The mathematical identity is S_d(lambda) = mean(lambda*rho/(1+lambda*rho)), rho being the positive penalty eigenvalues. The explicit dense baseline forms H=(I+lambda*Q)^(-1) at every candidate. Per-candidate arithmetic after setup is O(n^3) for dense inverse, O(r) for spectral smoothness and GCV, and O(nr) for spectral CV. Banded selected inversion is O(nd^2) and is a more meaningful structure-exploiting comparator. The results are implementation-specific.

## Appendix and reproducibility

The standalone LaTeX appendix is `technical-note.tex`. Run `pdflatex technical-note.tex` twice from this directory. It references the frozen publication tables and vector figures in Experiment012. Source-matched data: [archive commit 5413258a](https://github.com/heri-espino/trendestimation/tree/5413258a42c832435b1d893a16a28a95f451868c/paper/csda-numerical-methods-for-cv-I/experiments/experiment012/publication); [PC08 execution](https://github.com/heri-espino/trendestimation/actions/runs/48930036678). Preserve the original numerical archives and paper. Do not merge without authorization.
