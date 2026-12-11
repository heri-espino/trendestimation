# Grid-only benchmark: editorial revision plan

Status: proposed editorial plan, 2026-12-11. No manuscript rewrite, experiment rerun, PDF compilation, merge or submission is authorized by this planning commit. The author requests a fresh benchmark presentation focused on the fixed grid, without a separate supplementary paper. Implement the revision from the completed Experiment008 publication source, preserving the independent Experiment009 research.

## Scientific question and scope

Compare criterion-evaluation backends on exactly the same finite penalty grid, not optimizers or alternative grid coordinates. The fixed-grid benchmark is a controlled workload, not a claim of globally optimal tuning. Retain the theoretical contributions (spectral representation, normalized smoothness and its inverse, exact CV/GCV expressions and derivatives, nonconvexity and stationarity characterization, workload accounting).

## Frozen inputs

- Experiment008 primary 100-candidate benchmark: results/csda-I-experiment008-pc08-48682477314-a1, archive commit dda01459d0061600e7acef4a891f327ef6ccd263.
- Experiment005/006/007: preserve earlier 40/1000 candidate timing and failure-replay archives without pooling their runtimes with Experiment008.
- Experiment009: results/csda-I-experiment009-pc08-48686534835-a1, archive commit 2d5fd4f9111be052efc599ddf50c79b996a8c618; completed adaptive comparison, reserved for future research.
- Publication scope n=64,128,256,512, d=3, mu=0, beta-mixture signal, Gaussian noise SD 0.5, seeds 101–103, one BLAS thread and rotated method order. Full six-size raw grid archives remain available.
- Four backends: two-sided reduced DGESVD, right-only DGESVD, dense Gram eigendecomposition, banded Cholesky with Python selected inversion. Common CV/GCV kernels for spectral backends. Cache preparation once per independent search, not across criteria/series.

## Target manuscript structure (one subsection)

1. Design (one paragraph): state signal, pilot choice, four backends, two criteria, three realizations, sample sizes, shared log-penalty grid and endpoints. Retain the exact grid equation and distinguish 100 penalties from 100 optimizer iterations. 96 scheduled searches and 9600 planned score evaluations.
2. Timing and admissibility (one paragraph): first-score latency includes preparation; total runtime includes the grid and selected fit for completed searches; failed searches report elapsed time to termination without pretending to reconstruct a selected fit. Preserve original tolerance 1e-7 and score/fit parity checks.
3. Results (one compact table, one four-panel figure, two short paragraphs): use Experiment008 frozen table100 and timing100 values. Columns n, criterion, SVD, right-only, Gram, Banded; cells total elapsed ms (first-score latency). Mark partial Banded elapsed times with an asterisk. Figure panels CV/GCV by first-score latency/total elapsed time, common method colors, exact x ticks and logarithmic time axes. Do not draw partial Banded times as if they were completed-search observations; distinguish by marker and preferably dashed transition. No violin plots in manuscript. Report sample size of three per group; do not make inferential or hardware-independent speed claims.
4. Numerical accuracy and limitations: 84/96 valid searches; 24/24 for each spectral backend, 12/24 for Banded. 9504 attempted and 9492 completed scores. At n=256 Banded fails at candidate 98 (97 completed); at n=512 candidate 86 (85 completed); KKT backward errors 1.119e-7 to 1.244e-7. Failure pertains to implementation and numerical check, not mathematical existence or all banded solvers. At n=512 right-only CV/GCV medians 44.96/40.09 ms versus 56.63/52.53 ms two-sided and 75.12/70.65 ms Gram. Partial Banded 244.27/181.84 ms is not a validated speedup comparison. A single sentence may report that the maximum absolute relative score gap between 100-point and frozen 1000-point SVD grid minima is 0.02009% (finite-grid reference, not global certification). Do not imply grid size was changed to fix KKT failures.

## No supplementary paper

Retire supplement.tex and supplement.pdf from active submission/build scope, but do not delete historical sources or artifacts. Detailed raw timings, stage decompositions, failure indices/errors, violin plots, earlier grid tables, optimizer tables/figures and checksums belong in the repository/verified research archive. The nonconvexity proof is already in focused_cv_curvature.tex; retain it and its reproducibility reference. Keep any indispensable proof or definition in the main text or a short in-paper appendix if needed, not solely in external materials. The selected-inverse recurrence and detailed workload derivations can be linked as reproducibility notes where they are not required to establish a main theorem. Audit all references to the Supplement, including focused_beta.tex captions, focused_reproducibility.tex, and all figure/table references. Essential illustrative numerical values remain in the main paper; full numerical companion tables are archived.

## Future work only

Short concluding paragraph: compare derivative-free bounded Brent, Brent root refinement, safeguarded Newton/secant, bisection and L-BFGS-B with matched budgets and stopping rules. Distinguish algorithms that minimize a score from algorithms that find stationary roots. Compare log-lambda with normalized smoothness S as search coordinates, including inverse-map cost, analytic derivatives, preparation reuse, score/derivative counts and numerical admissibility. Equal candidate counts do not necessarily yield equal penalties or equal accuracy; distinguish matched-penalty evaluation from coordinate-specific grids. Do not present Experiment008/009 adaptive timing results as active manuscript evidence. Existing optimizer implementations and results are preserved. Retain the theoretical discussion of local refinement/nonconvexity but shorten implementation-specific catalogues.

## Implementation and verification checklist

- Check current branch head and concurrent-agent changes before editing. Start with focused_benchmark.tex, focused_refinement.tex, compact_conclusion.tex, focused_reproducibility.tex, focused_beta.tex, main.tex and active build workflows.
- Ensure the conclusion reflects four sample sizes (eight size/criterion cells), not obsolete twelve-cell/largest-size conclusions.
- Update abstract if necessary; maintain author-declaration headings and pending-confirmation status.
- Use verified frozen Experiment008 results, never invent timings or overwrite numeric archives. A render-only script can produce the final figure/table if cosmetic changes are needed.
- Stop compiling or packaging a separate supplement for this submission. Retain archived supplements and earlier source-matched PDFs.
- Rebuild main.pdf only; verify all references, STIX fonts, column margins, numerical values, partial markers and actual page count. Inspect final pages and figures. Archive source-matched PDF, build logs and checksums and update documentation. No merge without explicit authorization.
- Aim for a benchmark section around two pages including one figure and one table; exact page count depends on final layout, and is not a verified result yet.
