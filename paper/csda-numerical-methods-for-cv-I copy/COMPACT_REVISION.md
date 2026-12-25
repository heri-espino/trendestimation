## Superseding update — Experiment003 (2026-12-09)
The previous dashboard's local-linear continuation for every difference order is superseded. The experiment indexes polynomial degree p=0,...,5 and uses PLS difference order q=p+1; the endpoint-anchored continuation has exactly degree p, so p=0 is constant, p=1 linear and p=2 quadratic. The actual seed-32 figure and numerical outputs were regenerated on PCAG103A-08 in [Actions #48431175153](https://github.com/heri-espino/trendestimation/actions/runs/48431175153), with eight mathematical/output tests passing. The corrected abstract and 13-page manuscript were compiled from frozen outputs on PCAG103A-08 in [Actions #48433185260](https://github.com/heri-espino/trendestimation/actions/runs/48433185260); PDF SHA-256 `338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615`, embedded STIXGeneral/STIXMath. The sine-wave axis ends at x=7 with seven held-out samples. Experiment001 and Experiment002 remain preserved.

## Superseding scientific update — Experiment002 (2026-12-09)
The final compact manuscript now includes a new, reproducible extension of the noisy-sine example: d=0,...,5 and a 17-step held-out local-linear continuation through x=8. The original Experiment001 and its first eight held-out observations are preserved; new results live only in experiments/experiment002/outputs/. This is the sole authorized new experiment in this revision. No library API, unrelated benchmark or Part II manuscript is changed. See REPRODUCIBILITY.md and the Experiment002 README.

# Compact Part I editorial draft (2026-12-09)

Focus on direct SVD of D, normalized smoothness, exact criteria and practical grid plus local refinement. Preserve the original 24-page publication at afbd41fdce9a605c25e53e646bcc81dd10b16f74 and all original source files, figures and results. Main text uses new compact introduction, cost, algorithms and conclusion, with the exact witness, original model/criteria/smoothness and both frozen illustrations retained. Extended workload, selected-inverse, matrix examples and provenance remain in the source archive and original PDF, not in the compact PDF. The title removes "and structured" to match the narrower focus. Original main.pdf and checksum ledger are historical until a source-matched new build is published.

Verified library behavior at dbf494ebbd02793f3ec5767d061169e35c473fde: CV grid/Brent derivative refinement/bounded valley minimization; Newton, secant, bisection and Brent for smoothness inversion. Newton and L-BFGS-B for CV are described as alternatives, not claimed as implemented. No exact global guarantee from a finite mesh. Funding, CRediT and interests still need author confirmation. The advanced weighted manuscript is out of scope.

Build in this directory with latexmk -pdf -interaction=nonstopmode -file-line-error -halt-on-error main.tex; run python verify_layout.py main.log and inspect PDF pages. No landscape rotation is needed in compact main. The dedicated PR workflow builds a PDF and logs without overwriting the committed archival PDF. Target 14–16 pages is editorial, not a measured page count until compilation. No experiments or library changes.


## Second focused revision
No typeset appendix or Python listing; exact witness condensed in the main text, extended derivations preserved. Right-only reference projection and motivation for CV versus GCV and Cholesky clarified; optional CV refinements cited against the successful PR #168 source commit. See REPRODUCIBILITY.md. No new repository, no code or experiments changed, no new speedup claimed. The previous PDF remains archival until the new build is checked.

## Content-preserving condensation
Author clarified that shortening should preserve scientific content. Restored compact order/reference interpretation, joint order selection, workload formulas and amortization, crossover qualification, analytic first-difference spectrum and hybrid mapping, conditioning sensitivity and diagnostic checks, exact rational nonconvexity witness and unique minimum, general polynomial stationarity, and alternative smoother context. Extended tables/code remain archived. No new experiments, changed empirical results or new claims of speedup.


## Right-only preparation note
Explicit right-only LAPACK options, exact singular-vector output storage ratio 2-d/n and conditional additive work speedup below 2 under equal side costs. Not a timing result or library backend change; no positive modes removed. Existing experiments are frozen. Source-only edit; source-matched PDF to be archived by scoped PC08 build.


## Abbreviation and capitalization audit
Author requests first-use expansions independently in abstract and body, with Title Case technical names consistently (PLS, SVD, CV, GCV, RSS, RMSE, AICc, BIC, SURE, L-BFGS-B, OLS, LAPACK, CRediT, AI). Retain correct standard spelling L-BFGS-B and singular Criterion. Existing mathematical notation, tables, figure assets and numerical results unchanged. No rerun or API change. Rebuild from frozen results only.


## CSDA title revision
Author-approved title: Spectral Methods for Smoothing Parameter Selection in Penalized Least Squares. The running header and README heading match the new terminology. This is an editorial change only; retain frozen figures, numerical results and all other manuscripts. Build source-matched PDF on PC08.


## CSDA literature context
Added six verified CSDA references, restored relevant existing Garcia and Eilers citations, clarified forecast CV scope with Bergmeir and updated its pagination. See CSDA_LITERATURE_AUDIT.md for source-to-claim mapping. No numerical changes or new performance claims.


## Smoothness-first model formulation
The author requested s as the primary modelling coordinate. Equation (PLS) now uses Lambda_{n,d}(s) for s in [0,1), immediately defines the normalized trace map and inverse, and gives the separate constrained fit at s=1. The equivalent lambda-indexed notation is introduced explicitly for the original spectral proofs. The smoothness bijection states both extended inverse endpoints; the selection section writes minimization over the criterion-specific admissible smoothness domain. All existing labels, mathematical content, frozen numerical results and other manuscripts retained. No new experiment or library change.
