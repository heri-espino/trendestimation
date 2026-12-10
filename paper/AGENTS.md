**Banded partial-runtime publication revision completed (2026-12-10):** PCAG103A-08 (runner ID 21) workflow [#48673884822](https://github.com/heri-espino/trendestimation/actions/runs/48673884822) succeeded from source commit 157d276ffd8d3e635df2ab46e630891e57674b92. Immutable source-matched outputs are on results/csda-I-publication-n512-pc08-48673884822-a1 (archive commit 95e67766d0a8f3aa36fdb4b60b1c4bd36f1caea7). The main PDF is 16 pages, 615,824 bytes, SHA-256 5561B9562D2C106237ADAFFBD96F944D7ABA3E49409BBDF973346544E192564A; the 7-page Supplement is 180,306 bytes, SHA-256 806D800D8C7A4435DC579D6488681875CD3D4EB121EE1BB58EE716EE6D62FEB7. STIX fonts are embedded, no unresolved citations/references remain, and both hard column-margin checks pass. A pre-existing 123.627 pt overfull box at the main title block (maketitle, line 81) remains; no body paragraph exceeds the 0.5 pt threshold.

The publication range remains n=64,128,256,512. All Banded partial times are now retained with asterisks in the 40- and 1000-candidate timing tables and figures; the violin/box plot includes the 40-grid partial observations. The Supplement reports every failed run's elapsed time, failure index, completed candidate count and KKT backward error. Experiment007 replayed only the 12 publication-scope failed 40-grid Banded cases because Experiment005's original exception records did not retain elapsed time. These are instrumented replay times, not original Experiment005 wall times. Experiment006's 1000-grid elapsed-to-failure values are taken directly from its frozen raw records. No full experiment was rerun and no tolerance was changed.

40-grid median Banded partial times (ms): n=256 CV 57.36, GCV 41.62; n=512 CV 97.25, GCV 71.83. Corresponding first-score latencies (ms): 2.16, 1.81, 4.13, 3.39. The 40-grid KKT backward-error range is 1.318e-7 to 2.547e-7. Failures occur at candidate 40/40 for n=256 (39 completed) and 35/40 for n=512 (34 completed).

1000-grid median Banded partial times (ms): n=256 CV 1411.45, GCV 1044.35; n=512 CV 2447.09, GCV 1793.00. First-score latencies (ms): 2.21, 1.83, 4.24, 3.46. The KKT backward-error range is 1.009e-7 to 1.093e-7. Failures occur at candidates 984 or 986 for n=256 (983 or 985 completed) and candidate 857 for n=512 (856 completed). The unchanged KKT threshold is 1e-7.

The line-plot x axes now show only 64, 128, 256 and 512; asterisks appear on partial-search panels, not on first-score-only panels. The violin/box plot marks the partial Banded groups. The source branch PR #176 remains open and unmerged. Do not rerun Experiments005/006; Experiment007 is the targeted timing replay. Do not merge or submit without author authorization.

**CSDA Part I author declarations, AI-assisted software disclosure, and source-matched build (2026-12-09):** `paper/csda-numerical-methods-for-cv-I/sections/focused_declarations.tex` uses Elsevier-style headings: `CRediT authorship contribution statement`, `Funding`, `Declaration of competing interest`, `Data availability`, and `Declaration of generative AI and AI-assisted technologies in the manuscript preparation process`. The AI declaration covers manuscript preparation and selected coding assistance; the corresponding Methods disclosure is in `sections/focused_spectral.tex`. Historical model versions for the coding interactions were not consistently retained, and that limitation is stated rather than guessed. PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from manuscript source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13-page PDF, 502,987 bytes, SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral and STIXMath are embedded; the column-margin check passed with no overfull body paragraphs above 0.5 pt; no unresolved references or citations were reported. PDF and diagnostics are preserved on `results/csda-I-right-only-pc08-48438932637-a1`. No experiment was rerun. Funding, individual CRediT roles, and competing-interest statements remain pending confirmation by both authors; do not submit until confirmed. Part II PR #169 remains separate and unchanged.

**CSDA Part I Experiment003 and final source-matched build (2026-12-09):** The seed-32 experiment uses polynomial degree p=0,...,5 and PLS difference order q=p+1, with 64 training observations and seven held-out points ending at x≈6.981 (display axis x=7). PCAG103A-08 run #48431175153 generated the actual-data AwesomeFigures dashboard (observations as dots and continuous degree-matched continuations) and passed eight numerical/output tests; experiment source SHA 349949bd8418a92f30760a3d6ebbf674ae831543, results archive results/csda-I-experiment003-pc08-48431175153-a1. The corrected abstract was compiled separately from frozen experiment outputs on PCAG103A-08 in run #48433185260: 13 pages, embedded STIXGeneral/STIXMath, PDF SHA-256 338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615, source SHA a772875ccd5a9353abad5fc1c1eb682d50067fdd, build archive results/csda-I-right-only-pc08-48433185260-a1. CV selects p=5 at s=1; p=3 has the lowest seven-step held-out signal RMSE 0.0596 in this single realization. Forecast errors remain evaluation-only. Experiment001/002 and the separate weighted Part II remain unchanged.

The dedicated PC08 workflow is .github/workflows/csda-part-I-experiment003-pc08.yml. PR #171 has been merged into main as c51f268afee2f8813d37e6bfdad1c872f337d0fd; the source, actual-data figure, experiment outputs and compiled PDF are on main. The run generated all raw CSVs, profiles, table, findings, PDF/SVG/PNG and manifest; no library API changed. The experiment is a single fixed synthetic illustration, not forecast validation. Do not rerun or merge without authorization.

**Integrated Paper C source-matched release (2026-11-22):** [Actions #45088143254](https://github.com/heri-espino/trendestimation/actions/runs/45088143254) compiled the combined manuscript on PCAG103A-08 as **17 pages, 908993 bytes**, PDF SHA-256 `9a41b321d80a79621ee54dac5fa82bb88c82c76982dd6147ae10d7517348f8a5`; all scoped numerical identity tests passed. [Immutable complete build log/PDF/source fingerprints](https://github.com/heri-espino/trendestimation/tree/results/paper-c-integrated-precision-45088143254-a1/paper/builds/paper-c-integrated-precision-45088143254-a1). Its canonical 16-file checksum ledger has been regenerated using Git LF source bytes and passed to repository CI for final confirmation. Original 17-page PR #152 and 16-page PR #156 PDFs, Figure Atlas and all experiments are retained. No new simulation, independent true NGSIM jerk, validated interval coverage, journal submission or new page-by-page visual review is claimed.

**Paper C workflows / hashes (2026-11-18):** Manual PC08 dispatch supports `main` (atlas results-archive only) and scoped Paper C feature/fix/paper branches (source-SHA-guarded publication). The current publication SHA-256 manifest is verified by `python paper/ngsim-jerk-case-study/check_publication_hashes.py --check`; old hashes are retained separately. See [maintenance note](ngsim-jerk-case-study/notes/PUBLICATION_MAINTENANCE_2026-11-18.md). Current author authorization permits a routine merge only after validation; never submit papers without new explicit permission.

**Integrated paper drafts, 2026-11-14:** See [LATEST_PAPERS.md](LATEST_PAPERS.md) for direct PDF/LaTeX links to Springer, unified CSDA, and Paper C. Paper C review branch was integrated preserving root docs and the other two manuscripts. Its AwesomeFigures figures, `src/trendestimation/likelihood.py` Gaussian-REML clarification, and 12 experiment tests are retained. Do not mistake manuscript merge for journal submission or reproducibility re-run. Preserve raw data and archived original reports.

# Paper work — mandatory manuscript/experiment routing

**2026-11-22 three-manuscript precision-matrix editorial update:** A new source-verified derivation connects the Gaussian fixed-reference PLS information matrix `J = sigma_e^(-2)I + sigma_u^(-2) D^T D` to the normalized trace `S = tr(P J^(-1))/(n-d)`. Preserve distinct journal treatments (Springer numerical pipeline, CSDA proof, Paper C conditional jerk covariance), immutable experiments, and the 2007/2017 historical source distinction; details, tests, and PDF rebuild status in [PRECISION_MATRIX_CROSS_MANUSCRIPT_2026-11-22.md](PRECISION_MATRIX_CROSS_MANUSCRIPT_2026-11-22.md). The prior compiled PDFs are **not** automatically refreshed by a TeX update. Keep the conflicted standalone Paper C PR #152 for explicit reconciliation; no submission.


**Paper C extrapolation handoff (2026-11-05):** In addition to the
literature index below, read
[EXTRAPOLATION_RESEARCH_HANDOFF](ngsim-jerk-case-study/notes/EXTRAPOLATION_RESEARCH_HANDOFF.md),
[EXTRAPOLATION_DECOMPOSITION](ngsim-jerk-case-study/notes/EXTRAPOLATION_DECOMPOSITION.md),
[MU_POLICY_CATALOG](ngsim-jerk-case-study/notes/MU_POLICY_CATALOG.md),
and [EXTRAPOLATION_ABLATION_PLAN](ngsim-jerk-case-study/notes/EXTRAPOLATION_ABLATION_PLAN.md).
The user's new hypothesis is **d=3 PLS with nonzero reference
jerk plus local-polynomial extrapolation**, not a new PLS model.
Biessy 2025/2026 already performs WH extrapolation.
An exact fixed-S 2x2 decomposition is provided for testing
fit versus continuation contributions. No new empirical data, mu policies, forecast results or manuscript
edits are implied by these notes; a deterministic algebra regression
is provided in `ngsim-jerk-case-study/tests/`.
Any new scientific results belong in **Paper C** and a
separate reproducible experiment, not Springer Experiment011.


**Paper C primary literature notes (2026-11-05):** Before editing the NGSIM
manuscript, read [NGSIM annotated notes](ngsim-jerk-case-study/notes/README.md),
[the literature comparison](ngsim-jerk-case-study/notes/LITERATURE_REVIEW.md),
[the mathematical notes](ngsim-jerk-case-study/notes/MATHEMATICAL_NOTES.md)
and [prior novelty audit](ngsim-jerk-case-study/NOVELTY_AUDIT.md).
The examined primary sources include Fan (2024), Marczak–Buisson (2012),
Cao (2021), Zhu (2024), and Tang's arXiv source archive. No new empirical
evaluation or manuscript submission follows from the review.
**Do not describe estimated jerk as true physical jerk, the plug-in
mean as robust, or unconstrained PLS as guaranteeing kinematic limits.**


**Parallel editorial review (2026-11-04):** [draft PR #112](https://github.com/heri-espino/trendestimation/pull/112) contains targeted writing and mathematical corrections for the four publication tracks and a separate direct-weights draft. The [editorial literature audit](EDITORIAL_LITERATURE_AUDIT.md) records source support and unresolved checks. It does not supersede the Experiment011 case design or authorize merges/submissions. Preserve manuscript branches and experimental data.

**Integration status (2026-11-04):** the author authorized merging the open research PRs.
Read [cleanup audit](REPOSITORY_CLEANUP.md) and the current session handoff.
Use `origin/main` after integration; older “open/unmerged” statements below
are historical. Experiment011 remains 29 cases; Windows measurements are pending.


**Session continuation (2026-11-04): read [SESSION_HANDOFF.md](SESSION_HANDOFF.md) first.** It records the four-paper split, approved 29-case scope, current PRs, Windows missing-file diagnosis, exact results-worktree commands, and pending measurements. The next author action is the small 16-series/16-worker GCV pilot; the Windows campaign is not yet measured.

## Current author decision — focused Experiment011 (November 4, 2026)

Keep the original 21-case Experiment011 protocol and add only targeted
CV/GCV comparisons at **d=4** for **n=256, 1024, 2048, 4096**:
two pilot cases at n=256 and six confirm-stage cases at larger n,
**29 cases in total**. The n1024 confirm cells explicitly permit
a 750-million-work-unit cap so SVD can be compared with banded Cholesky
on the full M=100, R=3 grid; n2048/4096 use the feasible banded
backend only. All larger cases require the existing opt-in
`--allow-confirm`. No older run, criterion, or historical result
is overwritten.

An **optional throughput-only** `campaign.py parallel-series`
mode runs independent small series (n<=256, M<=1000) in spawned
processes, up to 32 workers, each with one BLAS thread. It writes
`runs_parallel/` with per-series checkpoints and real wall times.
It deliberately **does not replace** the serial shared-cache
single/multiple-series latency benchmark. The author's 32 logical
processors are a capacity ceiling, not proof that 32 workers
will run faster than 8 or 16. The old 252,000-cell factorial is
retained only as an archival index, **not** a new study mandate.


The preserved original Experiment008 full factorial has 252,000 planned method-workload-coordinate cells, from seven n values, six d values, three reference-mean policies, two data scales, five criteria, 10 implemented complete pipelines, two coordinate mapping policies, two single-S workloads and eight grid-workload variants. See `paper/benchmarks/experiment011/full_plan.py` (a non-executing Experiment008 planner wrapper). Experiment011 now has 29 active cases; the old full factorial is a background reference, not a mandate to run all cells. Never present the full eligibility manifest as real observations or imply that all infeasible dense large-n cells have been timed. Benchmark goal is computing time against the genuine naive inverse, not RMSE.



This file applies to all manuscript and benchmark artifacts below `paper/`. Read the root `README.md`, `AGENTS.md`, `AI_HANDOFF.md` and `paper/PUBLICATION_MAP.md` **before editing**. Preserve previously accepted experiments, raw data and all other agents' open PR branches.

## Authoritative manuscript routing

- **CSDA A (precision/spectral mathematics):** `paper/csda-spectral-smoothness/`. High-precision numerical validation, shift-free spectra and intrinsic estimator reliability.
- **CSDA B (cost theory):** `paper/csda-computational-costs/`; current authoring is on **PR #109**, which is not main. Mathematical operation-count and memory models, proof of selected-inverse sufficiency, conditional crossover, plus only bounded illustrative timings and jerk context. Do not duplicate the theoretical contribution in another journal.
- **Springer Computational Statistics (actual implementation and timing):** `paper/main.tex` and `paper/sections/`, using the official Springer `sn-jnl` class. Existing PDF is archived. This research follow-up is `paper/benchmarks/experiment011/`, with agent brief `paper/SPRINGER_AGENT_BRIEF.md` and readiness ledger `paper/SPRINGER_READINESS.md`. Source-controlled stage cases and numerical QA come **before** any new best-method assertion.
- **NGSIM physical application:** `paper/ngsim-jerk-case-study/`. Real FHWA vehicle-position data, d=3 third differences, training-only data mean, separate extrapolation and observed-future errors. No measured true jerk or native TrendSmoother forecasting claim.
- **Historical SN Computer Science draft:** `paper/computational-statistics-submission/`. This is **not** the canonical Springer Computational Statistics source `paper/main.tex`. Do not change its journal or formatting by mistake.

## General scientific standards

1. Preserve every original CSV, JSON, source program, TeX, figure, log and environment manifest. New outputs get new paths or branches, never overwrites.
2. Distinguish mathematical arithmetic counts from measured seconds and separate solver fit-only timings from *complete* CV/GCV/AICc/BIC/ML selection cost. CHOLMOD plus separately charged banded diagnostics is a hybrid, not pure CHOLMOD.
3. Compare matched statistical objectives, candidate S values, input seeds, n,d,R,M,mean policy, criterion, numerical validity and hardware. Do not mix one-worker latency and eight-worker throughput or call a resource skip a completed fast result.
4. `mu='data'` is a response-dependent plug-in of observed d-th differences. Fixed-mu leave-one-out CV is only conditional when that mean is estimated on full training observations. RSS-BIC has an ill-posed interpolation boundary. MLE score conventions may differ by a lambda-independent offset.
5. Use AwesomeFigures and the **actual journal's LaTeX style**; document fonts, output dimensions, and retain vector PDF/PGF where appropriate. Never fabricate computational or physical results for illustrations.
6. Independently validate numerical scores before attributing measured winner rankings. The Experiment010 matched 48-row BIC pilot has just two repeats and cannot certify an n/d/C surface.
7. Separate source branches, worktrees, tasks and PRs for concurrent agents. Do not merge a research or manuscript PR without explicit authorization.
8. At handoff, update `AGENTS.md`, `AI_HANDOFF.md`, the relevant experiment README and the Springer readiness ledger with exact completed work, what was not done, reproduction commands, PR/branch SHA and required next steps.

For the Springer campaign, only `campaign.py run --case ...` executes a declared case. The default plan/list commands never start an expensive full factorial. A confirmation-stage run requires `--allow-confirm`. The tiny GitHub Actions smoke is not the user's Windows VM runtime dataset. The source of truth for results is the committed, user-verified result branch and its raw rows.
