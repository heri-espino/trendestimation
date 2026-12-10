**Experiment006 follow-up (2026-12-10):** Author requests 1000 candidates, precise grid/caching description, KKT failure localization, forecast panel (a) y-axis [-1,6], and numerical tables for every figure. Preserve 40-point Experiment005 and prior PDF; use matched new experiment, unchanged tolerances, instrumented banded 40-point replay, full raw outcomes, and a new frozen-data forecast renderer. Main timing tables cover both timing line figures; supplementary tables cover other figures and stage/count details. No merge authorized. See Experiment006 README.

**Experiment005 completed (2026-12-10):** PC08 [run 48493396116](https://github.com/heri-espino/trendestimation/actions/runs/48493396116), source `e32fc728dcbf0c1f2e40a5f5410ad303d829990a`, immutable outputs `f7e3a08bfa626596e86886f10d9cf00e43e5697c`. Pilot d=3, pooled RMSE 0.1630253. Valid searches: SVD 36/36, Right 36/36, Gram 30/36, Banded 12/36; Gram n=2048 fit error exceeded 2e-6, banded n>=256 stopped at existing KKT threshold 1e-7. Preserve all results including failed rows; do not rerun or relax thresholds. Right-only faster than two-sided in every median total-time cell; conditional comparisons only. Two verified beta CV minima at s=.3164,.8597. Active manuscript updated with numerical interpretation; compile-only workflow verifies archived hashes and rebuilds. No merge authorization for PR176. Author declarations and Zenodo verification remain pending.

**Experiment005 beta-mixture revision (2026-12-10):** New isolated branch `research/csda-I-beta-experiment005`. Use Cortés-Toto et al. (2017), Eq. 24, beta mixture, sigma=.5, no seasonality; keep Experiment001–004 and all prior sine figures immutable. Pilot d=1..6 on independent seeds, benchmark fixed selected d over n=64..2048, CV/GCV, two-sided and true right-only DGESVD, Gram, banded Cholesky. Retain first-score latency and full timings; preserve numerical failures. New beta examples use in-domain holdout. Compile on PC08, preserve outputs and open PR; no merge without explicit authorization for this revision. See Experiment005 README.

**Author-authorized follow-up (2026-12-10):** Remove the literature comparison table in favor of prose; retain the timing table and add a four-panel violin/box/point plot from all 72 frozen Experiment004 timings. Three observations per group: log-runtime KDE is illustrative, not inferential. Use provisional Zenodo DOIs 10.5281/zenodo.25031200 (research) and 10.5281/zenodo.25036047 (software); final archive contents/version require verification before submission. No experiment rerun. PC08 rebuild uses tracked frozen outputs, not expiring artifacts. Author explicitly authorizes merging this scoped Part I PR after validation; do not submit to the journal. Prior 14-page verified build is archived at `c864d422661b181717466afe495947956bbd0742`.

**Experiment004 execution (2026-12-09):** PC08 run [48467064340](https://github.com/heri-espino/trendestimation/actions/runs/48467064340), source `85994636d8722ec046b911156eef65a43c465106`, completed all 72 method–series searches with numerical parity, maximum scaled score discrepancy 2.09e-13. Six of eight fully matched cells had smallest median total time for SVD, two for banded, zero for Gram. The comparison includes a Python selected-inverse kernel, and no universal speed conclusion follows. Main/supplement PDFs compiled but a body margin overflow and supplement path overflow require correction. Exact outputs were uploaded as artifact 16364296477; the next run reuses these, verifies hashes, and compiles only. No numerical rerun.

**Editorial revision (2026-12-09):** See [EDITORIAL_REVISION.md](EDITORIAL_REVISION.md) and [Experiment004](experiments/experiment004/README.md) for the compact matched comparison, frozen-data figure redesign, and supplementary derivations. The new PDF is pending the source-matched PC08 run; older PDFs are archival until then. Declarations need joint author confirmation.

**CSDA Part I author declarations, AI-assisted software disclosure, and source-matched build (2026-12-09):** `paper/csda-numerical-methods-for-cv-I/sections/focused_declarations.tex` uses Elsevier-style headings: `CRediT authorship contribution statement`, `Funding`, `Declaration of competing interest`, `Data availability`, and `Declaration of generative AI and AI-assisted technologies in the manuscript preparation process`. The AI declaration covers manuscript preparation and selected coding assistance; the corresponding Methods disclosure is in `sections/focused_spectral.tex`. Historical model versions for the coding interactions were not consistently retained, and that limitation is stated rather than guessed. PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from manuscript source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13-page PDF, 502,987 bytes, SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral and STIXMath are embedded; the column-margin check passed with no overfull body paragraphs above 0.5 pt; no unresolved references or citations were reported. PDF and diagnostics are preserved on `results/csda-I-right-only-pc08-48438932637-a1`. No experiment was rerun. Funding, individual CRediT roles, and competing-interest statements remain pending confirmation by both authors; do not submit until confirmed. Part II PR #169 remains separate and unchanged.

**CSDA Part I Experiment003 and final source-matched build (2026-12-09):** The seed-32 experiment uses polynomial degree p=0,...,5 and PLS difference order q=p+1, with 64 training observations and seven held-out points ending at x≈6.981 (display axis x=7). PCAG103A-08 run #48431175153 generated the actual-data AwesomeFigures dashboard (observations as dots and continuous degree-matched continuations) and passed eight numerical/output tests; experiment source SHA 349949bd8418a92f30760a3d6ebbf674ae831543, results archive results/csda-I-experiment003-pc08-48431175153-a1. The corrected abstract was compiled separately from frozen experiment outputs on PCAG103A-08 in run #48433185260: 13 pages, embedded STIXGeneral/STIXMath, PDF SHA-256 338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615, source SHA a772875ccd5a9353abad5fc1c1eb682d50067fdd, build archive results/csda-I-right-only-pc08-48433185260-a1. CV selects p=5 at s=1; p=3 has the lowest seven-step held-out signal RMSE 0.0596 in this single realization. Forecast errors remain evaluation-only. PR #171 was merged into main as c51f268afee2f8813d37e6bfdad1c872f337d0fd. Experiment001/002 and the separate weighted Part II remain unchanged.

**2026-12-09 Experiment002 complete:** The final order-and-smoothness dashboard and selection table now use the reproducible 17-step extension, orders d=0,...,5, and the original seed-32 training realization. The first eight held-out observations and first-eight forecasts for d=0,...,4 are checked against Experiment001; nine new held-out observations extend the horizon to x=8. The figure uses observations as points, continuous marker-free curves, AwesomeFigures 0.1.0, and embedded STIXGeneral. See the Experiment002 README and manifest. The original Experiment001 outputs remain unchanged.

**Smoothness-first formulation:** The PLS objective is indexed by s in [0,1], with the inverse trace map defined immediately below it and a separate constrained endpoint. Lambda is retained as the auxiliary penalty coordinate. See `sections/focused_model.tex` and `sections/smoothness.tex`. No numerical changes.

**CSDA literature:** See [CSDA_LITERATURE_AUDIT.md](CSDA_LITERATURE_AUDIT.md) for verified bibliographic records and exact citation roles. Rebuild from frozen assets only.

**Abbreviation audit:** Technical names are expanded on first use and use consistent Title Case in the active abstract and manuscript. See COMPACT_REVISION.md. No numerical changes.

**Right-only note:** See `sections/focused_spectral.tex` for the right spectral sufficiency argument, storage ratio and conditional preparation cost model. No new experiment or measured speedup. Compile from frozen results only; see PR build archive.

**Focused draft reproducibility:** [REPRODUCIBILITY.md](REPRODUCIBILITY.md) indexes code, frozen data, supplementary proofs and build instructions.

**Compact editorial draft:** See [COMPACT_REVISION.md](COMPACT_REVISION.md). The checked-in original PDF and build ledger are historical pending a new source-matched build. Build the compact `main.tex` as directed in the revision note; do not run the old landscape rotation script for this version.

# Spectral Methods for Smoothing Parameter Selection in Penalized Least Squares

Independent theoretical manuscript, not submitted. Restored from the author-supplied 20-page unified manuscript (matching Git source at 6ec125ad955b549e135db12218ca8166d6f4b790, original main.tex blob b572204ca1f9a6388f2e281a6b81593e9d12be88). Only this numerical paper is revised. The Gaussian paper, unified paper and Springer manuscript remain unchanged.

## Scope
- Full deterministic PLS, difference-order interpretation, polynomial nullspace, direct SVD and Gram equivalence, shift-free reconstruction, normalized S and inverse, exact CV/GCV/AICc/residual BIC.
- Full structured algorithm comparison, selected-inverse recurrences, two landscape tables (method costs and reference provenance), amortized work and memory, stability and workload policy, fixed third-order worked example.
- New explicit derivations: concavity and inverse brackets, deletion identity, residual/trace reductions, interior score derivatives, four workload cases. These algebraic developments require coauthor review. No experiments, timing, implementation benchmark or Gaussian likelihood/precision section. Retained historic audits in provenance/ refer to the ORIGINAL unified manuscript, not the scope of this article. Existing prior numerical manuscript and figures are preserved in Git history (publication commit 6ec125ad955b549e135db12218ca8166d6f4b790) and original archives; not evidence in this theory paper.
- Existing bibliography files and CAS template retained verbatim.

## Build
From this directory: pdflatex -interaction=nonstopmode -halt-on-error main.tex; bibtex main; repeat pdflatex three times. Run python verify_layout.py main.log and python rotate_landscape_tables.py main.pdf (pypdf), then the latter with --check. ZIP includes modular sections, bibliographies, template and icons, PDF and logs. No experimental or numerical runner invoked; PC08 is used only for typesetting and packaging. Review rendered pages, source and declarations before submission.


## CV nonconvexity and algorithm addendum
The current revision retains all original non-Gaussian theory,
the third-order matrix example, cost and provenance tables, and restores
the former code-and-figure teaching format using a four-point CV
counterexample (not a Gaussian example). It adds the complete retained-SVD
pseudocode, exact nonconvexity of CV and CV-RMSE in S, rational
stationarity, Sturm signs and the certified unique minimum of the
counterexample. The general polynomial theorem is about exact arithmetic,
not a practical universal optimizer or a proof that every series is
nonconvex/multimodal. Brent and quasi-Newton are future refinement paths.

Before compiling, run `python figures/cv_nonconvex/render.py` from this directory.
Requires NumPy, SciPy, Matplotlib; uses Python's exact Fraction arithmetic
for the Sturm certificate. The renderer independently checks spectral CV
against direct deletion solves and the rational formula. The figure and
CSV/JSON outputs are illustrative, not a new benchmark experiment.
The build ZIP contains only this new figure directory, not legacy
empirical graphics tracked for historical continuity.

## Noisy-sine illustration
Run `python figures/cv_noisy_sine/render.py` after the four-point renderer. The fixed n=64, d=3, mu=0, seed=32, noise SD=0.4 series illustrates two local minima. The analytic log-penalty derivative is scanned on [-25,35] and its three sign-changing roots refined with Brent; direct deletion verifies the stationary scores. The figure, exact generated observations, profile, stationary points and metadata are included in the ZIP. The lower detected minimum is not an exact global certificate. The seed was selected to illustrate multimodality, not to estimate its prevalence. No benchmarks rerun.

## Algebra-first editorial revision
Main text now has six sections: introduction, foundations, criteria and general curvature, computational methods and amortization, one noisy-sine illustration, discussion. The exact four-point witness and Sturm certificate, third-order matrices, numerical workload examples, supplementary algorithm tables and provenance are in appendices. The earlier four-point code and plot remain source assets, not duplicated in print. Run `python figures/cv_noisy_sine/verify_library_example.py` with repository src on PYTHONPATH after rendering; this executes the exact listing included using lstinputlisting. Library CV returns MSE and the listing takes the square root. Retained source history: 7c631dd383db1bfe8323142a90b5a73ae31fbed6.

## Selector comparison addendum
Section 3 includes the exact CV–GCV gap and known-variance SURE; Section 5 compares CV, GCV, residual AICc/BIC, SURE and the realized oracle on the existing sine example. Run `python figures/selector_comparison/render.py` to verify the archived table and render the comparison. The renderer checks the same frozen realization and stores the selected fits and profile. No new benchmark or general risk ranking. BIC interpolation is a limit, not a finite optimum. SURE and oracle have additional information.

## Spectral lineage clarification
The existing introduction now gives the Demmler–Reinsch (1975) sampled-value spline penalty, Biessy (2026, Sec. 6.4) discrete Gram eigendecomposition and direct reduced SVD of D, with the common shrinkage law. It distinguishes the exact full Gram basis from optional rank truncation; no claim of first SVD, first exact CV or new shrinkage law. Model and algorithm paragraphs cross-reference this progression. No computations, figures, library changes or new benchmarks.
