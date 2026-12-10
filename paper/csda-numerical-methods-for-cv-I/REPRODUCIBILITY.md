**Publication-scope revision (2026-12-10):** The author has restricted the current CSDA Part I paper and all timing figures/tables to $n=64,128,256,512$. Full Experiment005/006 raw records for $n=1024,2048$ remain preserved in the CSV archives and manifests but are excluded from the publication-facing comparisons. This is a render-only editorial update; no benchmark is rerun and no tolerance changes. On PCAG103A-08, the workflow verifies the frozen six-size archives, regenerates Experiment005/006 tables and timing figures from CSVs, checks output hashes and compiles the manuscript and Supplement. See experiments/experiment006/README.md and experiments/experiment006/render_publication.py. PR #176 remains open; do not merge without authorization.

**Experiment006 completed on PCAG103A-08 (2026-12-10):** [Actions #48648430283](https://github.com/heri-espino/trendestimation/actions/runs/48648430283), source \`6a790c5f04a4f282a15bb4fd73d6dbc3d7a41bf1\`, results branch \`results/csda-I-grid1000-pc08-48648430283-a1\`, archival commit \`e811b0411c18d42114bc58ad8a5ea3609a3899e8\`. The run executed 144 searches with 1,000 candidates each; 141,074 finite scores were completed, 120 searches reached a selected fit and 114 passed parity. Valid counts: full SVD 36/36, right-only SVD 36/36, Gram 30/36, Banded 12/36. Gram's six failures were fit-parity failures at n=2048; Banded's 24 failures were KKT terminations at n>=256. The 24-case instrumented replay of Experiment005's original 40-grid Banded failures reproduced all 24 at indices 34–40. No tolerance was changed. Main PDF: 16 pages, SHA-256 \`DE61DFC490573265C261B16933BCEAC75D2EBB6E722E6F8B2A106D2536439829\`; supplement: 8 pages, SHA-256 \`9B9532859DFA408095382E9FD7669D63EFE885699C09EFFAFE30911C07258E1F\`. STIX embedded; main and supplement margin checks passed; final logs have no unresolved references/citations. Full findings, reproduction command and tables are in the Experiment006 README on the results branch. **Do not rerun or merge without authorization.** PR #176 remains open.

**Experiment006 follow-up (2026-12-10):** Author requests 1000 candidates, precise grid/caching description, KKT failure localization, forecast panel (a) y-axis [-1,6], and numerical tables for every figure. Preserve 40-point Experiment005 and prior PDF; use matched new experiment, unchanged tolerances, instrumented banded 40-point replay, full raw outcomes, and a new frozen-data forecast renderer. Main timing tables cover both timing line figures; supplementary tables cover other figures and stage/count details. No merge authorized. See Experiment006 README.

**Experiment005 completed (2026-12-10):** PC08 [run 48493396116](https://github.com/heri-espino/trendestimation/actions/runs/48493396116), source `e32fc728dcbf0c1f2e40a5f5410ad303d829990a`, immutable outputs `f7e3a08bfa626596e86886f10d9cf00e43e5697c`. Pilot d=3, pooled RMSE 0.1630253. Valid searches: SVD 36/36, Right 36/36, Gram 30/36, Banded 12/36; Gram n=2048 fit error exceeded 2e-6, banded n>=256 stopped at existing KKT threshold 1e-7. Preserve all results including failed rows; do not rerun or relax thresholds. Right-only faster than two-sided in every median total-time cell; conditional comparisons only. Two verified beta CV minima at s=.3164,.8597. Active manuscript updated with numerical interpretation; compile-only workflow verifies archived hashes and rebuilds. No merge authorization for PR176. Author declarations and Zenodo verification remain pending.

**Experiment005 timing-summary regeneration:** The timing table and findings are deterministically rendered from the frozen `experiments/experiment005/outputs/raw_timings.csv` and `pilot.json` by `experiments/experiment005/render_summary.py`. Run it with `--write` to regenerate only the two LaTeX summary files and their manifest hashes, or `--check` to verify them. This is not a numerical rerun. Completed Gram timings at $n=2048$ are shown with `*` despite fit-parity failure; Banded KKT failures at $n\geq256$ are marked `*` without a runtime because no complete search finished. Figures and validated comparisons exclude failed searches.

**Experiment005 beta-mixture revision (2026-12-10):** New isolated branch `research/csda-I-beta-experiment005`. Use Cortés-Toto et al. (2017), Eq. 24, beta mixture, sigma=.5, no seasonality; keep Experiment001–004 and all prior sine figures immutable. Pilot d=1..6 on independent seeds, benchmark fixed selected d over n=64..2048, CV/GCV, two-sided and true right-only DGESVD, Gram, banded Cholesky. Retain first-score latency and full timings; preserve numerical failures. New beta examples use in-domain holdout. Compile on PC08, preserve outputs and open PR; no merge without explicit authorization for this revision. See Experiment005 README.

**Author-authorized follow-up (2026-12-10):** Remove the literature comparison table in favor of prose; retain the timing table and add a four-panel violin/box/point plot from all 72 frozen Experiment004 timings. Three observations per group: log-runtime KDE is illustrative, not inferential. Use provisional Zenodo DOIs 10.5281/zenodo.25031200 (research) and 10.5281/zenodo.25036047 (software); final archive contents/version require verification before submission. No experiment rerun. PC08 rebuild uses tracked frozen outputs, not expiring artifacts. Author explicitly authorizes merging this scoped Part I PR after validation; do not submit to the journal. Prior 14-page verified build is archived at `c864d422661b181717466afe495947956bbd0742`.

**Experiment004 execution (2026-12-09):** PC08 run [48467064340](https://github.com/heri-espino/trendestimation/actions/runs/48467064340), source `85994636d8722ec046b911156eef65a43c465106`, completed all 72 method–series searches with numerical parity, maximum scaled score discrepancy 2.09e-13. Six of eight fully matched cells had smallest median total time for SVD, two for banded, zero for Gram. The comparison includes a Python selected-inverse kernel, and no universal speed conclusion follows. Main/supplement PDFs compiled but a body margin overflow and supplement path overflow require correction. Exact outputs were uploaded as artifact 16364296477; the next run reuses these, verifies hashes, and compiles only. No numerical rerun.

## Editorial revision and Experiment004 (2026-12-09)
The scoped revision starts from `aeb9f312d8eb2a190e086e6d3514245bc007549a`. The PC08 workflow records the exact source SHA in the new Experiment004 manifest, generated figure hashes, supplement/main PDF hashes and immutable results branch. Run the new benchmark only, then `python editorial_render.py` from this directory (reads frozen CSVs). Compile `main.tex` with CAS and `supplement.tex` separately. The historical source records below are retained, not the current build identity. No historical experiment rerun.

**CSDA Part I author declarations, AI-assisted software disclosure, and source-matched build (2026-12-09):** `paper/csda-numerical-methods-for-cv-I/sections/focused_declarations.tex` uses Elsevier-style headings: `CRediT authorship contribution statement`, `Funding`, `Declaration of competing interest`, `Data availability`, and `Declaration of generative AI and AI-assisted technologies in the manuscript preparation process`. The AI declaration covers manuscript preparation and selected coding assistance; the corresponding Methods disclosure is in `sections/focused_spectral.tex`. Historical model versions for the coding interactions were not consistently retained, and that limitation is stated rather than guessed. PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from manuscript source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13-page PDF, 502,987 bytes, SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral and STIXMath are embedded; the column-margin check passed with no overfull body paragraphs above 0.5 pt; no unresolved references or citations were reported. PDF and diagnostics are preserved on `results/csda-I-right-only-pc08-48438932637-a1`. No experiment was rerun. Funding, individual CRediT roles, and competing-interest statements remain pending confirmation by both authors; do not submit until confirmed. Part II PR #169 remains separate and unchanged.

# Reproduce the focused Part I paper

The existing repository is the single source of truth. No second repository, duplicated library, new data or benchmark has been created. Original full-length paper: commit afbd41fdce9a605c25e53e646bcc81dd10b16f74; previous compact source: 464b353f241c1d9a256f94ef570dffe99444326d. The code revision implementing all named CV methods is f170eb48f80822609ef1ec946e85dfc6e3ae6d42 (PR #168; CI, numerical QA and Sphinx checks completed successfully before this edit, not yet merged at that time).

- Code: src/trendestimation/criteria.py, core.py and tests/test_cv_refinement_methods.py at that pinned commit.
- Exact nonconvexity proof, stationary polynomial and Sturm certificate: sections/appendix_cv_witness.tex (preserved outside the typeset manuscript).
- Existing selected sine example: figures/cv_noisy_sine/ (library_example.py, renderer, frozen outputs and verification).
- Existing selector comparison: figures/selector_comparison/ and provenance/selector-comparison/.
- Additional structured-algorithm derivations: sections/algorithms.tex, complexity.tex, stability.tex, policy.tex, appendix_workloads.tex, appendix_methods.tex, algorithm_provenance.tex and third_difference_example.tex.
- All original sources and archived PDF remain available; main.tex is now a focused paper without an appendix or code listing. No numerical evidence has been changed.

From a checkout of the pinned implementation revision, install in a clean environment with python -m pip install -e . and pytest. Run python -m pytest tests/test_cv_refinement_methods.py tests/test_cv_derivative_optimizer.py tests/test_smoothness_search_space.py -q. In the paper checkout, use latexmk -pdf -interaction=nonstopmode -file-line-error -halt-on-error main.tex (CAS STIX toolchain) and python verify_layout.py main.log. To reproduce examples using the pinned library, use its installed package in an environment without another source path overriding it. The existing figure metadata and original source revision govern the archived illustrations; do not overwrite them by running new experiments.

Right-only formulation is a mathematical equivalence: rho, V and g=diag(rho)^(-1) V^T D^T 1 suffice; mu=0 needs no g. Actual library still forms full SVD and computes g via U. No claim of a right-only implementation or timing advantage. Zero-penalty CV in the library is undefined; the figures use the analytic right limit instead. Finite scans are not certified global optimizers.

The content-preserving revision restores the original complete-workload bounds, numerical qualifications, derivative interpretation and algebraic stationarity to the main article. Full tables and expanded proofs remain archived. No change to frozen results.


New author-requested extension: [Experiment001](experiments/experiment001/README.md), five orders, held-out eight-step illustration and AwesomeFigures. Generated results remain isolated until verified.

Right-only note: direct DGESVD can request only the reduced right basis; 2-d/n refers only to singular-vector output storage, not peak memory. Conditional speedup model assumes equal side work and positive common work; actual implementation remains full SVD. No experiments rerun.

Smoothness-first editorial revision: the same estimator is reparameterized by s with lambda=Lambda_{n,d}(s); s=1 is the constrained projection. Criterion selection uses its own admissible domain. Existing code, figure inputs and outcomes are unchanged; build only.


## Experiment002 — difference order and extended extrapolation

The new Figure 2 and selection table are generated by the Experiment002 runner. The author-approved PCAG103A-08 run is Actions #48423092653; source SHA a4fb39d9f593da9b8563c5237dccde592c856d43; archived outputs are in experiments/experiment002/outputs/ and on results branch results/csda-I-experiment002-pc08-48423092653-a1.

The run preserves the original 64 training observations, seed 32, noise SD 0.4, and first eight held-out observations from Experiment001. It adds nine held-out observations (17 future samples total), evaluates d=0,...,5, and plots the local-linear continuation through x=8. CV uses training data only. Seven output tests passed; the PDF figure embeds STIXGeneral. The manifest records Python 3.11.17, NumPy 2.4.6, SciPy 1.17.1, Matplotlib 3.11.2 and AwesomeFigures 0.1.0.

The joint CV choice is d=5, S=0.9828968, CV RMSE 0.42110. The largest absolute continuation slope is 0.09846 at d=3. Eight-to-17-step forecast RMSE increases for d=3 (0.0602 to 0.3134) and d=4 (0.0127 to 0.2271); d=5 has 17-step RMSE 0.1589. The effect is nonmonotone and based on one synthetic realization. Regularizing the local continuation slope is a proposed extension, not implemented or tested.

Reproduce with the existing Conda environment:
~~~powershell
$env:PYTHONPATH = (Join-Path $PWD "src")
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment002/run.py
conda run -n trendestimation python -m pytest paper/csda-numerical-methods-for-cv-I/experiments/experiment002/test_outputs.py -q
~~~
Do not rerun Experiment001; its data and outputs are preserved.


## Experiment003 — degree-matched polynomial continuation to x=7

The source and results are in experiments/experiment003/. The author-requested convention is polynomial degree p=0,...,5 with PLS difference order q=p+1. At mu=0, the s=1 constrained fit belongs to ker(D_q), the sampled polynomial space of degree at most p. Finite-s CV-selected fits are not generally polynomials; the extrapolation is a separate endpoint-anchored degree-p local polynomial fitted to the final eight fitted values. Its coordinate is u=sample_step/(window-1).

Run on PCAG103A-08 in [Actions #48430380052](https://github.com/heri-espino/trendestimation/actions/runs/48430380052). Eight tests passed. The original 64 training values and first seven holdout values are preserved exactly from Experiment002. The x-axis ends at 7; the final held-out sample is at x=6.9813170. The experiment uses seed 32, noise SD 0.4, mu=0, a 6001-point log-penalty grid [-25,35] and bounded refinement of detected local minima. AwesomeFigures 0.1.0 and STIXGeneral were used.

The joint CV choice is p=5 (q=6) at s=1, CV RMSE 0.4188649. The best seven-step held-out signal RMSE among the CV-selected degree continuations is 0.0596193 at p=3; p=5 gives 0.7137196. The largest scaled coefficient norm is 0.9043508 at p=2. Forecast errors are evaluation-only, not selection criteria. One synthetic realization does not establish expected forecast risk or a general degree ranking.

The source-matched Part I PDF was compiled in the same run: 13 pages, SHA-256 2fdc5e746c4734f1027ce9cee1e64445ac9f24c1c2b8c41f765c193e2ff618a0. Result branch: results/csda-I-experiment003-pc08-48430380052-a1; result commit 77b6b0af1560dab96202a62c8d4ed59ba48fc878.

Reproduce with the existing Conda environment:
~~~powershell
$env:PYTHONPATH = (Join-Path $PWD "src")
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment003/run.py
conda run -n trendestimation python -m pytest paper/csda-numerical-methods-for-cv-I/experiments/experiment003/test_outputs.py -q
~~~
Do not overwrite Experiment001 or Experiment002.


## Final source-matched manuscript build (2026-12-09)

Experiment003 and its actual-data AwesomeFigures dashboard were generated on PCAG103A-08 in [Actions #48431175153](https://github.com/heri-espino/trendestimation/actions/runs/48431175153), with eight mathematical/output tests passing. After correcting the abstract to describe the polynomial-degree-matched continuation, the 13-page Part I PDF was compiled from frozen outputs on PCAG103A-08 in [Actions #48433185260](https://github.com/heri-espino/trendestimation/actions/runs/48433185260). Source SHA: `a772875ccd5a9353abad5fc1c1eb682d50067fdd`; result branch: `results/csda-I-right-only-pc08-48433185260-a1`; PDF SHA-256: `338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615`. The build verifies the CAS column margin and embedded STIXGeneral/STIXMath fonts. The experiment was not rerun for the abstract-only change.
