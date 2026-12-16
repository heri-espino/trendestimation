**Abstract and future-work editorial revision (author request, 2026-12-16):** Expand Bayesian Information Criterion (BIC) on first abstract use. Remove claims about library implementations of optimization algorithms; retain mathematical search procedure and describe Brent, bisection, safeguarded Newton/secant and L-BFGS-B only as future comparative research, distinguishing smoothness inversion and criterion minimization. Add fixed SPD covariance precision weighting W=R^{-1}, Cholesky whitening and transformed SVD D_d L^{-1} as future research, with original-grid deletion, loss/covariance and estimated-W caveats. Remove incidental library references from spectral section while preserving benchmark facts. No new numerical results or weighted-method implementation, no changed plots or tables; compile-only PC08, reproducibility statement still pending, no automatic merge.

**Logarithmic timing dashboards (author request, 2026-12-16):** Use the already verified Experiment031 first_score_log and total_elapsed_log PDFs in the formal single-column manuscript, replacing the linear first-score and clipped total-time views. All 420 medians strictly positive; measured first-score range 0.074899988--5449.0658 ms, total range 0.495499931--165945.3993 ms. Shared per-dashboard base-10 y-axis bounds 0.01--10000 and 0.1--1000000 ms, respectively. Full Naive curve restored. Same original palette, 2x3 layout, detached spines and unclipped markers. Update captions only; no rerender or benchmark rerun, no changes to other figures/tables or pending reproducibility statement. Verify exact archived PDF hashes and compile on PC08. No automatic merge.

**Formal manuscript revision (author request, 2026-12-16):** Rewrite Sections 5 and 6 as self-contained journal prose; eliminate internal experiment identifiers, machine labels, archive/repository references in visible text, retain scientific protocol, actual paired results, numerical discrepancy definitions and substantive limitations. Reproducibility and data/code availability statements pending; preserve AI disclosure and other declarations. No changes to figure/table values, citations, historical artifacts or numerical computations. Compile-only PC08 from latest verified Experiment032 PDF commit ac0a8eaa. No automatic merge.

**Experiment032 (author request):** Zoom only the total elapsed timing dashboard to a shared 0--7500 ms axis, ticks every 2500 ms, based on largest non-Naive median 6073.8204 ms (SVD, CV, M=400, n=2048). Naive line clipped at ceiling, out-of-view Naive markers omitted rather than capped; all 210 original medians preserved, full-range and log dashboards remain Experiment031. Keep requested palette, detached spine endpoints, unclipped in-range markers and original 2x3 layout. All other figures and tables unchanged. PC08 render-only then compile; no benchmark rerun or automatic merge. Previous Experiment031 canonical dependency build 49863978292 succeeded, source-matched PDF archived at 16cd1c50.

**Canonical AwesomeFigures source (author correction):** Install directly from https://github.com/awesomefigures/awesomefigures at commit a9760351c1f72ccf7a1a2ef2ff14136d6e280d88. This is the GitHub-distributed library, not a PyPI release. Use its existing `awesomefigures` import and exact requested palette configuration. Preserve previous numerical records and use PC08 for rendering and compilation only.

**Experiment031 dependency correction:** Initial PC08 run 49863316336 failed before rendering: `contrastcolors` was renamed to `awesomefigures`, not available under its old PyPI name. Install the actual author-owned public library at immutable commit d673decd59132094d0763c9e22d4fd6098ff6def; use its unchanged register_palette/plot_scheme API. Keep sparse timing lines/markers vector, dense artists rasterized at 600 dpi; disable implicit cycle markers/linestyles and preserve explicit axis geometry. Upload final PDF artifacts only on successful rendering and compilation to avoid presenting old PDF as new. Previous numerical archives untouched.

**Experiment031 (author request, 2026-12-16):** Preserve Experiment030 successful PC08 run 49861412224 and PDF commit 61d385c. Correct clipped markers with padded plotting viewports and unclipped marker artists; terminate each x-spine exactly at first/last tick, preserve y-spine bounds and original timing ticks/scales. Use requested ContrastColors heri style Arial, 70/160/250/340 hues, ratio 1.4, start luminance .48, chroma .23, alpha .8, white preserve-apparent background, original o/s/^/D markers; retain Naive as distinct neutral gray v baseline. Export at 600 dpi. Preserve 2x3 and all original panel arrangements, seven sizes, 840 timing values, tables, forecast paths. No benchmark rerun or auto merge. Require actual contrastcolors package and Arial; log package/palette manifest; install only if absent. PC08 rendering/compilation and separate archival branch.

**Experiment030 (author request):** Cancel Experiment028 run 49858115958 for now, preserve any completed shard archives. Compile on PC08 using all 6,510 completed searches through n=2048, single-column CAS 2.4 with original 2-by-3 dashboards and all original panel layouts. Detached left/bottom spines 5 pt outward, black 0.8 pt, outward ticks, no minor ticks or grids. Preserve all 840 timing values, exact limits/ticks, original tables, archived forecast paths; beta figure reconstructs only fixed archived curve/minima, no optimization. New render-only archive; no timing rerun or automatic merge. PR #197 preview compiled but failed archive due to stale path; superseded by this revision.

**Experiment028 (author request, 2026-12-16):** Continue only n=4096 with SVD, Right, Gram and Banded; Naive excluded by design, not a failure. Six new serial shards, 744 searches and 186,000 candidate evaluations scheduled, combined with 6,510 completed historical searches for 7,254 scheduled searches and 1,813,500 scores. Preserve Experiment027 source-matched seven-size PDF at f83208d3906f6805147b0a9138169e118fd188c7 (build 49857276891 succeeded). No timing rerun through n=2048. New Experiment028 presentation, explicit not-scheduled cells, no synthetic timings; same protocol and actual numerical failure handling. Rebuild after six archived shards and update PR #194; no automatic merge. Human visual review outstanding.

**Experiment027 scope finalized by author (2026-12-16):** Cancelled original PC08 run 49772166211 after all 12 n=1024/2048 shards completed: 1,860/1,860 searches and 465,000/465,000 scores. Six n=4096 jobs cancelled; no 4096 data included. Combined with frozen Experiment026: 6,510 searches and 1,627,500 scores across seven sizes. Rebuild from immutable existing archives only, no timing rerun. Incorporate PR #195's difference-order and log-coordinate editorial source at c3b41dd65bbd0b51d6398b2ca7aa9f5e5fb3be03. Rebuild PDF and update PR #194 (Part I); no automatic merge. Cancellation workflow succeeded and original run confirmed cancelled. Human visual inspection separate from automated verification.

**Experiment027 (author request, 2026-12-16):** Add n=1024,2048,4096 to Experiment026's 31-seed matched comparison. Preserve all earlier timings; 18 independently archived serial shards, 2,790 new searches and 697,500 scheduled scores, combined 7,440 searches and 1,860,000 scores. Same algorithms, one BLAS thread, no numerical acceptance cutoffs; genuine failures recorded. Aggregate, render and compile after complete shards; separate PR, no automatic merge. See `paper/csda-numerical-methods-for-cv-I/experiments/experiment027/README.md`. Experiment026 completed all 4,650 searches, all 3,720 nonreference minimizers agreed, and PR #193 merged; previous workflow failed only its shallow-checkout ancestry guard. No numerical rerun of Experiment026.

**Experiment026 (author request, 2026-12-16):** New 31-seed matched empirical-reference beta benchmark, seeds 0--30, five sizes, two grids, three criteria, five methods. No residual/parity acceptance cutoffs in timed workload. Record 4,650 searches and 1,162,500 scheduled scores, complete-only median times and continuous numerical agreement; archive genuine failures separately. Fresh grid mapping, frozen earlier experiments, PC08 build. Author authorized main merge after successful validation. See `paper/csda-numerical-methods-for-cv-I/experiments/experiment026/README.md`. No results claimed before execution.

**Part I consolidation (2026-12-13):** Author authorized merge of PR #187; merged at 1a194b14b6d6612846e27403fb8f2c5a7210d753. Final PDF on main matches PC08 archive 8d78aa59f5460cedd0629a766e4b4d31ab929ea5 (16 pages, four figures, three tables). All 12 retired-branch candidates are verified ancestors of main and recorded under `paper/archives/branch-cleanup/README.md` and `notes/branch-cleanup-inventory-20261213.json`; cleanup preserves exact tags and excludes changed refs, active workflows and open PRs. Independent Paper I.2 draft PR #185 retained; no authorization to merge it in this request. No numerical rerun or manuscript change.

**Experiment014 completed (2026-12-12):** PC08 [run #49009516158](https://github.com/heri-espino/trendestimation/actions/runs/49009516158) succeeded from source ebe6e092bcc65cb85e0e9d244a4e5979e78e554f; immutable compiled archive fe405ee1b78d54af6b3110f3fc378c98a2d3ac88. PDF 15 pages, 557460 bytes, SHA-256 62A95EE87504C756B8BFF87F44D51DBF75D5BE2F1DA18A8D3C1B6436139D2EBB. 300 primary and 60 separate relaxed Banded searches (90,000 scheduled scores). Strict M=100: 14988/15000 completed, validated SVD/Right/Gram/Banded/Naive 30/30/30/18/30 of 30 each. M=400: 59934/60000 completed (59952 attempted), valid 30/30/24/12/30. Relaxed Banded validates 30/30 and 18/30. At n=512, dense/right median ratios CV/GCV 43.01/46.27 at M=100, 125.94/168.98 at M=400; compare within this run only, absolute times differ from Experiment012. Median paired smoothness changes .0022/.0026 and relative fit changes .0055/.0049. Earlier archives preserved. Two separate base-2 semilog-y figures, linear x, shared corresponding axis limits, sparse major ticks, no minor ticks, common legend; one grouped table. Fonts, citations, column margins, footer totals, output checksums and float audit pass. Figure 1 p10, Table 1/Figure 2 p11, Figure 3 p12, linear Figure 4 p13. Visual review pp1,9–13 and both standalone timing PNGs; residual whitespace pp10/12 remains. No exact CPU SKU verified (processor family/model recorded). Author expressly authorized merge of PR #186 (including earlier editorial revision); no journal submission or unconfirmed declarations changed.

**Second repository consolidation (2026-12-12):** PRs #182 (Part I numerical narrative and float placement) and #184 (Part I.2 development pilot) are merged by author request. Part I retains the validated 14-page source-matched PDF from PC08 run #48945043820. Part I.2 Experiment011 is a bounded development pilot only; full campaign and confirmation are not authorized by this merge. Standalone Experiment012 technical note and historical float-review images were imported verbatim. All historical branch snapshots are indexed in `paper/archives/branch-cleanup/README.md`; use immutable commit URLs after deletion. No numerical experiment rerun or submission in this consolidation.

**Experiment013 final-figure build completed (2026-12-11):** PC08 [run #48936446683](https://github.com/heri-espino/trendestimation/actions/runs/48936446683) succeeded from source a6e5d1525f179ca5426fb2d52fab56f9aefb6e37; immutable archive commit 20670b45f7d9d67ddc486c78dec3305327e3ed97, branch `results/csda-I-experiment013-pc08-48936446683-a1`. Main PDF: 15 pages, 528626 bytes, SHA-256 FF167E94C0DC90E7642F2575D9D2A84B4374782477525C17364184AC9E94E8F1. STIX embedded, margin/reference and replacement-caption checks passed; generated figure visually inspected, not every PDF page. All 12 results match local reference within verification tolerances; shared noise, OLS equivalence, holdout invariance and hashes verified. Both criteria select d=2, s=1; historical/future RMSE .0607001/.1645497. Only final forecast figure replaced; earlier beta CV-minima figure and all benchmark/Experiment011 outputs unchanged. No supplement or journal submission. PR #181.

**Experiment013 final-figure revision (author request, 2026-12-11):** Replace only the final beta-mixture extrapolation figure in CSDA Part I with the linear-trend counterpart. Keep the earlier beta-mixture CV-minima figure and all archived Experiment011/012 outputs. Reproduce Experiment013 on PC08, verify the 12 reference rows, shared noise and OLS equivalence, compile main only and archive source-matched outputs. No other manuscripts or benchmarks changed. See scoped PR; build validation required before any integration.

**Experiment012/013 integration (2026-12-11):** PR #180 was retargeted to main. The two distinct studies originally shared Experiment012; the naive-inversion pilot and successful five-backend PC08 extension retain Experiment012, while the paired linear-trend illustration is now Experiment013. Experiment012 publication results and source-matched PDF are imported verbatim from archive commit 5413258a42c832435b1d893a16a28a95f451868c, PC08 run #48930036678, source d1ae72d2f859188e49df094d1fee7523b9613601. The run reports 120 searches, 108 validated searches, 11,988/12,000 scores completed and 2,400/2,400 inverse-map targets validated. Experiment013 retains the committed reference CSV, original algorithm, and candidate TeX; full generated series and figure still require reproduction and archival before incorporating its text into the canonical manuscript. Both criteria select d=2, s=1 in the single local realization; no general forecasting claim. No prior experiment rerun, new compilation, or journal submission as part of this integration.

**Repository consolidation (2026-12-11):** PRs #174, #176, #177 and #178 are merged. See [branch archive inventory](paper/archives/branch-cleanup/README.md) for the immutable original branch tips and the exact archived PR #174 files. Historical build results and upstream release variants were integrated into main's commit ancestry, not substituted for active sources. Experiment012's pilot is on main, but its branch advanced concurrently and has a live publication/build workflow; re-audit its latest head and preserve source-matched outputs before deleting it. No new experiment or journal submission was performed by the cleanup. Do not delete any branch that has new commits or active workflows.

**Banded partial-runtime publication revision completed (2026-12-10):** PCAG103A-08 (runner ID 21) workflow [#48673884822](https://github.com/heri-espino/trendestimation/actions/runs/48673884822) succeeded from source commit 157d276ffd8d3e635df2ab46e630891e57674b92. Immutable source-matched outputs are on results/csda-I-publication-n512-pc08-48673884822-a1 (archive commit 95e67766d0a8f3aa36fdb4b60b1c4bd36f1caea7). The main PDF is 16 pages, 615,824 bytes, SHA-256 5561B9562D2C106237ADAFFBD96F944D7ABA3E49409BBDF973346544E192564A; the 7-page Supplement is 180,306 bytes, SHA-256 806D800D8C7A4435DC579D6488681875CD3D4EB121EE1BB58EE716EE6D62FEB7. STIX fonts are embedded, no unresolved citations/references remain, and both hard column-margin checks pass. A pre-existing 123.627 pt overfull box at the main title block (maketitle, line 81) remains; no body paragraph exceeds the 0.5 pt threshold.

The publication range remains n=64,128,256,512. All Banded partial times are now retained with asterisks in the 40- and 1000-candidate timing tables and figures; the violin/box plot includes the 40-grid partial observations. The Supplement reports every failed run's elapsed time, failure index, completed candidate count and KKT backward error. Experiment007 replayed only the 12 publication-scope failed 40-grid Banded cases because Experiment005's original exception records did not retain elapsed time. These are instrumented replay times, not original Experiment005 wall times. Experiment006's 1000-grid elapsed-to-failure values are taken directly from its frozen raw records. No full experiment was rerun and no tolerance was changed.

40-grid median Banded partial times (ms): n=256 CV 57.36, GCV 41.62; n=512 CV 97.25, GCV 71.83. Corresponding first-score latencies (ms): 2.16, 1.81, 4.13, 3.39. The 40-grid KKT backward-error range is 1.318e-7 to 2.547e-7. Failures occur at candidate 40/40 for n=256 (39 completed) and 35/40 for n=512 (34 completed).

1000-grid median Banded partial times (ms): n=256 CV 1411.45, GCV 1044.35; n=512 CV 2447.09, GCV 1793.00. First-score latencies (ms): 2.21, 1.83, 4.24, 3.46. The KKT backward-error range is 1.009e-7 to 1.093e-7. Failures occur at candidates 984 or 986 for n=256 (983 or 985 completed) and candidate 857 for n=512 (856 completed). The unchanged KKT threshold is 1e-7.

The line-plot x axes now show only 64, 128, 256 and 512; asterisks appear on partial-search panels, not on first-score-only panels. The violin/box plot marks the partial Banded groups. The source branch PR #176 remains open and unmerged. Do not rerun Experiments005/006; Experiment007 is the targeted timing replay. Do not merge or submit without author authorization.

**CSDA Part II (new weighted manuscript):** `paper/csda-numerical-methods-for-cv-II/` is a distinct companion study with precision construction, raw/weighted CV, covariance-aware SURE, and paired synthetic experiments. Its source-matched 7-page PDF was compiled on PCAG103A-08 in [run #48442721438](https://github.com/heri-espino/trendestimation/actions/runs/48442721438) from source `c05af1f1df06a3c51fa9a52c9c7412567f604171` (SHA-256 `3603DA04BC2AE7D3CF3D2B7775FE0E6CDA209993B37358EC6D6845126973BA7B`). STIXGeneral/STIXMath are embedded; hard column-margin and cross-reference checks passed. Experiment001–003 outputs remain frozen; no experiment was rerun. This is a research draft, not a journal submission.

**CSDA Part I author declarations, AI-assisted software disclosure, and source-matched build (2026-12-09):** `paper/csda-numerical-methods-for-cv-I/sections/focused_declarations.tex` uses Elsevier-style headings: `CRediT authorship contribution statement`, `Funding`, `Declaration of competing interest`, `Data availability`, and `Declaration of generative AI and AI-assisted technologies in the manuscript preparation process`. The AI declaration covers manuscript preparation and selected coding assistance; the corresponding Methods disclosure is in `sections/focused_spectral.tex`. Historical model versions for the coding interactions were not consistently retained, and that limitation is stated rather than guessed. PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from manuscript source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13-page PDF, 502,987 bytes, SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral and STIXMath are embedded; the column-margin check passed with no overfull body paragraphs above 0.5 pt; no unresolved references or citations were reported. PDF and diagnostics are preserved on `results/csda-I-right-only-pc08-48438932637-a1`. No experiment was rerun. Funding, individual CRediT roles, and competing-interest statements remain pending confirmation by both authors; do not submit until confirmed. Part II PR #169 remains separate and unchanged.

**CSDA Part I Experiment003 and final source-matched build (2026-12-09):** The seed-32 experiment uses polynomial degree p=0,...,5 and PLS difference order q=p+1, with 64 training observations and seven held-out points ending at x≈6.981 (display axis x=7). PCAG103A-08 run #48431175153 generated the actual-data AwesomeFigures dashboard (observations as dots and continuous degree-matched continuations) and passed eight numerical/output tests; experiment source SHA 349949bd8418a92f30760a3d6ebbf674ae831543, results archive results/csda-I-experiment003-pc08-48431175153-a1. The corrected abstract was compiled separately from frozen experiment outputs on PCAG103A-08 in run #48433185260: 13 pages, embedded STIXGeneral/STIXMath, PDF SHA-256 338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615, source SHA a772875ccd5a9353abad5fc1c1eb682d50067fdd, build archive results/csda-I-right-only-pc08-48433185260-a1. CV selects p=5 at s=1; p=3 has the lowest seven-step held-out signal RMSE 0.0596 in this single realization. Forecast errors remain evaluation-only. Experiment001/002 and the separate weighted Part II remain unchanged.

Do not rerun Experiment003 or earlier experiments without explicit authorization. Preserve the p/q distinction: p is polynomial degree for the continuation; q=p+1 is the PLS difference order. The finite-smoothness CV trend is not generally a polynomial; only the constrained s=1 limit lies in ker(D_q). The local polynomial forecast is a separate rule. Keep Part II and the advanced weighted manuscript untouched.

**2026-12-09 CSDA Part I release:** The 13-page source-matched Part I PDF is archived at build #48423311607 (SHA-256 196408832208f2e9038dd976ae24e8004d10d3ad9b37ba66d5834c70c024b646). Experiment002 run #48423092653 passed seven tests, adds d=5 and 17-step held-out extrapolation, and preserves Experiment001. PR #170 has been merged into main as f0af7be; leave Part II PR #169 and the advanced weighted manuscript untouched. See paper/LATEST_PAPERS.md and paper/CSDA_NUMERICAL_SPLIT.md.

**CV refinement extension (2026-12-09):** See [notes/cv_refinement_methods.md](notes/cv_refinement_methods.md) for optional CV-only Newton, secant, bisection, Brent and L-BFGS-B methods, unchanged defaults and test instructions. No new benchmark or global-optimality claim.

**2026-12-08 CSDA split provenance (historical):** The original 24-page unweighted, direct-SVD numerical manuscript was restored under paper/csda-numerical-methods-for-cv-I/. Its 2026-12-09 compact Part I evolution and Experiment002 are documented in paper/CSDA_NUMERICAL_SPLIT.md. The advanced weighted manuscript remains unchanged.

**Paper C precision history-preserving integration (2026-11-22):** PR #152 has been reconciled with merged PR #156 without rebasing away either history. The 17-page original precision revision is archived separately, while the combined source retains original Guerrero normalization, six established design properties, and the conditional physical-jerk covariance. The integrated 17-page source-matched PDF and 16-file Git-blob-based publication inventory were verified by PC08 Actions #45088143254; final repository CI approval is required before merging PR #152. See paper/ngsim-jerk-case-study/notes/INTEGRATED_PRECISION_RECONCILIATION_2026-11-22.md; no experiments or journal submission.

**Paper C normalized precision mathematics source and PDF verified (2026-11-19):** [Guerrero/Cortés-Toto source audit](paper/ngsim-jerk-case-study/notes/NORMALIZED_SMOOTHNESS_RELATIVE_PRECISION_PRIMARY_SOURCE_2026-11-19.md) now explains exactly why Guerrero's index tends to 1−d/n but the library's rank-normalized S tends to 1, and derives both Theil-type relative precision and differenced-noise covariance attribution. Six grounded PLS design advantages explicitly distinguished from invention and universal accuracy. [Windows PC08 #44490200179](https://github.com/heri-espino/trendestimation/actions/runs/44490200179) compiled the 17-page paper (SHA-256 409096cb0a9d75195c60da263070a27ec109db779b8f3d007a84ae77ca0357c3), tested the identities, verified 30 original figures and 12-page supplement, inspected every page and updated 16-file canonical publication hashes. Temp scoped build workflow removed; canonical workflows manual-only. No experiments rerun, no journal submission.

**Paper C normalized smoothness/precision addendum (2026-11-19):** Read [primary source mathematical audit](paper/ngsim-jerk-case-study/notes/NORMALIZED_SMOOTHNESS_RELATIVE_PRECISION_PRIMARY_SOURCE_2026-11-19.md) before interpreting S. The Guerrero 2007 index is original n-normalized, with upper limit 1−d/n; current PLS library uses m=n−d positive-penalty normalization giving S in [0,1]. Its trace fraction refers to precision supplied by the roughness model, and equivalently a conditional differenced-observation noise-covariance fraction, never sensor accuracy. Six established design advantages and their limitations are stated in Paper C; only the combined application and comparisons are distinctive. After editing, build source-matched PDF, inspect all pages, refresh 16-file canonical hash ledger; do not rerun frozen experiments.

**Springer broad-grid follow-up (2026-11-19):** The new [Experiment013](paper/benchmarks/experiment013/README.md) makes d=1,2,3 explicit across 7 n values, 3 full-criterion implementations, 5 selection criteria, M=10/100/1000/10000 and 100 seed streams. It adds M=1 amortization, resource-skipped cell masks and an independent Windows PowerShell runner with resume and results-branch publication. Script creation does not constitute benchmark execution; retain Experiment011's 97-seed results and original Springer PDF until real Experiment013 source-audited data and publication review. No journal submission.

**Paper C verified 2026-11-19 SOA build:** A 51-entry bibliography and 15-page compiled manuscript passed [Windows #44485951302](https://github.com/heri-espino/trendestimation/actions/runs/44485951302), full 30-asset audit, and visual inspection of every page. PDF SHA-256 b0a6ed86acbfda78f3ed9dfa7e56384140ec65526cabfa42d1bfd30f60a4922d. [Immutable archive](https://github.com/heri-espino/trendestimation/tree/results/paper-c-pdf-pc08-44485951302-a1/paper/builds/pc08-paper-c-44485951302-a1). All 16 canonical publication hashes refreshed; mainline manual-only workflows and frozen experiments preserved. [Primary-source method audit](paper/ngsim-jerk-case-study/notes/SOA_JERK_PRIMARY_SOURCE_REVIEW_2026-11-19.md). No journal submission.

**Paper C full-source state-of-the-art revision (2026-11-19):** See [SOA_JERK_PRIMARY_SOURCE_REVIEW_2026-11-19.md](paper/ngsim-jerk-case-study/notes/SOA_JERK_PRIMARY_SOURCE_REVIEW_2026-11-19.md). Eight author-supplied full papers (including scanned 2013 NGSIM and 1989 Hansen work) were read and their methodological claims mapped to Paper C. Nine primary citations were placed in Introduction, Methods, calibration, NGSIM and Discussion, including 2026 contemporary reconstruction; all new BibTeX keys resolved and no duplicate entries. Paper C remains a citation-only scientific editorial revision, not new experiments. A source-matched Windows Elsevier PDF, immutable visual audit and canonical 16-file SHA-256 ledger are mandatory before merging. No journal submission.

**Springer extension (2026-11-19, protocol only):** A scoped follow-up introduces non-overwriting seed indices s100–s102 for the existing 97-seed Experiment011 campaign and a separate homogeneous 100-seed, three-method incremental complete-criterion study. See `paper/benchmarks/experiment012/README.md` and the updated `paper/SPRINGER_READINESS.md`. These are not measured results. Keep original 97-seed manuscript claims and archives until the new Windows jobs finish, their numerical validity is audited, and the paper is rebuilt.

**Paper C noisy jerk/NGSIM prior art (2026-11-19):** Read [targeted jerk estimation and NGSIM literature audit](paper/ngsim-jerk-case-study/notes/JERK_NOISE_NGSIM_LITERATURE_REVIEW_2026-11-19.md) after the comprehensive handoff. It explicitly distinguishes nonzero-reference d=3 PLS from minimum jerk, two-stage *constrained* third-order QP (Fan 2024), acceleration/CAN-based Kalman jerk estimation, noisy numerical differentiation, and video-based NGSIM quality corrections. Current 42-entry bibliography and source-matched 14-page PDF remain unchanged until a guarded, manual-only PC08 build; no new experiment and no journal submission.

**Paper C second citation-selection note (2026-11-19):** See [dependence and inference reference audit](paper/ngsim-jerk-case-study/notes/DEPENDENCE_AND_INFERENCE_REFERENCE_SELECTION.md). Five new published sources are ranked by methodological relevance, with warnings against treating 200 NGSIM episodes as iid or using only five coarse blocks for unsupported inference. This docs-only pass preserves the 42-entry compiled bibliography, current PDFs/16-file checksums, experiments and manual-only manuscript build policy; any citation insertion requires a separately validated PDF rebuild.

**Paper C verified citation revision (2026-11-18):** The [methods-to-source literature audit](paper/ngsim-jerk-case-study/notes/METHODS_CITATION_AUDIT.md) adds eleven classic statistical, numerical-differentiation and NGSIM data-quality references and places citations across all six Paper C sections. The manuscript was compiled on Windows in #44456072648, all 14 pages reviewed, no unresolved citations, 30 frozen AwesomeFigures assets validated; this work uses the **newer mainline manual-only workflow and 16-file publication checksum discipline** from maintenance PR #142. Preserve all Experiment004–008 and previously compiled archives; no journal submission.

**Paper C maintenance (2026-11-18):** The PC08 atlas/manuscript workflows are manual and safely accept `main` or scoped Paper C branches; `main` atlas builds publish only to a fresh results branch, never to `main` itself. The active 16-file publication SHA-256 ledger is checked using `python paper/ngsim-jerk-case-study/check_publication_hashes.py --check`; legacy hashes remain archived. See [maintenance details](paper/ngsim-jerk-case-study/notes/PUBLICATION_MAINTENANCE_2026-11-18.md). Do not rerun Experiments004–008. The author's newer standing permission permits merging only validated, scoped PRs; journal submission requires separate permission.

**Paper C master agent handoff (verified 2026-11-18):** [Read the complete Paper C manuscript, math, experiments, results, 10+8 AwesomeFigures, merge status and reproducibility instructions](paper/ngsim-jerk-case-study/notes/NEXT_AGENT_COMPREHENSIVE_HANDOFF_2026-11-18.md). PR #133 merged into `main` Nov 14; older notes saying it remains open are stale. Work from live `main` on a scoped branch; never rerun Experiments004–008 or merge historical alternate PRs blindly; never submit a journal manuscript without author permission.

**Current manuscript integration (2026-11-14):** The three active research draft PDFs are indexed in [paper/LATEST_PAPERS.md](paper/LATEST_PAPERS.md). Springer and the unified CSDA theory paper, with the latest AwesomeFigures plots, are merged into `main`; the latest Paper C third-order PLS manuscript and 12-page atlas are integrated by a conflict-resolved merge preserving all existing mainline shared files. No journal submission, new experiment or solver change. Keep separate manuscripts and raw data/archived results intact. The divergent Paper C editorial alternative PR #132 was not substituted for the approved review/atlas branch.

**2026-11-14 Springer visualization integration:** The visualization002 AwesomeFigures gallery for the canonical Springer paper produced 42 vector/PDF/SVG/PNG figures (9 primary using official Springer 372pt LaTeX/PGF fonts; 33 supplementary in a standalone gallery). See `paper/benchmarks/experiment011/pc08_empirical/visualization002/README.md` and `FINAL_VERIFICATION.md`, successful PC08 Actions #43630631770, and visualization PR #135 stacked on manuscript PR #126. All data read from frozen, hash-audited Experiment011 tensor; 10/10 source-only tests passed; no new numerical experiments. Do not overwrite any other paper, raw results, source/backup or concurrent agent branch. Merge only the visualization PR into manuscript branch as specifically authorized; #126 and #124 remain separate.

# AGENTS.md — trendestimation research repository

**Experiment011 completion update (2026-11-09):** The author reports **2813/2813 case-seed jobs recorded, remaining 0**, on the Windows VM. Read the [completed-campaign handoff](paper/benchmarks/experiment011/handoff/COMPLETION_HANDOFF.md) and [Springer analysis prompt](paper/benchmarks/experiment011/handoff/SPRINGER_ANALYSIS_AGENT_PROMPT.md) before following older pending-run instructions. Final raw data acquisition, verified backup and numerical/timing analysis remain pending; GitHub still has only the inspected 2338-job checkpoint. Preserve local raw files and use the documented no-automatic-publication backup procedure. These observations include 24/1/12-worker phases and must not be pooled as isolated-latency measurements.

**New Paper C handoff (2026-11-05):** Future agents working on
the FHWA NGSIM application **must** begin with
[nonzero-reference extrapolation research](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_RESEARCH_HANDOFF.md)
and its [exact fit-vs-continuation decomposition](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_DECOMPOSITION.md),
[training-only mu options](paper/ngsim-jerk-case-study/notes/MU_POLICY_CATALOG.md),
and [planned experiment001 protocol](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_ABLATION_PLAN.md).
The `d=3, mu!=0` extrapolation claim is **unverified novelty**;
Whittaker-Henderson extrapolation is established by Biessy (2025/2026).
The current code implements a **separate** local continuation and
only `zero`/`sample` mu. Do not mistake planned policies or
2x2 ablations for completed experiments. Preserve original NGSIM
figures, raw data, results, and other agents' branches/PRs.


**Paper-only compilation (2026-11-04):** See [paper/BUILD_ON_PC08.md](paper/BUILD_ON_PC08.md). The manual workflow uses `PCAG103A-08` and Conda `trendestimation` to compile seven LaTeX entrypoints without figure regeneration, downloads or benchmarks. Its output is an independent archive branch with PDF/log/hash provenance, not a direct write to `main`. Do not confuse this with the Experiment011 Windows benchmark runner. Editorial PR #112 has been merged; older descriptions of it as unmerged are historical.

**Integration status (2026-11-04):** the author authorized merging the open research PRs.
Read [cleanup audit](paper/REPOSITORY_CLEANUP.md) and the current session handoff.
Use `origin/main` after integration; older “open/unmerged” statements below
are historical. Experiment011 remains 29 cases; Windows measurements are pending.


**Session continuation (2026-11-04): read [SESSION_HANDOFF.md](paper/SESSION_HANDOFF.md) first.** It records the four-paper split, approved 29-case scope, current PRs, Windows missing-file diagnosis, exact results-worktree commands, and pending measurements. The next author action is the small 16-series/16-worker GCV pilot; the Windows campaign is not yet measured.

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


The current author-approved Springer timing study is the focused 29-case Experiment011 design. The historical 252,000-cell Experiment008 planned factorial is retained for provenance but is **not** a requested execution schedule. `paper/benchmarks/experiment011/full_plan.py` reuses the existing Experiment008 planner to index all n,d,mu,amplitude,criteria, 10 methods, four workloads and grid densities, including explicit memory/work skips. The full index does NOT contain observed times. Experiment011 `cases.json` is the author-approved targeted experiment, avoiding rerunning expensive old samples; the end dataset is long-form raw timing plus eligibility/status masks, paired naive speedups, mean/median and independent-block uncertainty. Direct-S and mapped-lambda compare mapping strategies over the same S values, not separately optimized continuous objectives. No RMSE. Preserve all original Experiment008–010 rows and do not trigger 252,000 full runs without explicit review.




## Publication map and Springer experiment011 agent routing (2026-11-03)

**First read** `paper/PUBLICATION_MAP.md`, `paper/AGENTS.md`,
`paper/SPRINGER_AGENT_BRIEF.md` and
`paper/SPRINGER_READINESS.md` before touching any manuscript,
paper figure or benchmark. The canonical Springer *Computational
Statistics* source is `paper/main.tex`; it is **not** the
historical `paper/computational-statistics-submission/` SN
Computer Science paper, the two Elsevier CSDA drafts, or the
separate FHWA NGSIM jerk/forecast application.
CSDA A owns numerical precision, CSDA B owns the theory of
complexity, Springer owns measured complete-criterion implementation
and criterion-specific crossover, and NGSIM owns physical
third-difference applications.

New `paper/benchmarks/experiment011/` is a **prepared,
bounded** 29-case design (2 smoke, 15 pilot, 12 confirm) that calls the existing reviewed
Experiment006 complete-criterion runner without pulling in the
open nested Experiment010 research PR stack. It has explicit
smoke/pilot/confirm gates, independent blocks with rotated
method ordering, source/hardware provenance and float64
selected-S/score QA; do not claim its plan is measured
data. A successful hosted smoke is not Windows benchmark
evidence. Never run the full factorial automatically.
Future agents must work on separate branches and scopes,
push all actual raw results with QA, and update the readiness
ledger. Never merge without explicit authorization.

## Paper B reproducibility revision (November 2026)

Open PR #109 targets the theory-first CAS article
`paper/csda-computational-costs/main.tex`. Read its new
`sections/decision_examples.tex`, `THEORY_HANDOFF.md`,
`SOURCE_AUDIT.md`, frozen `data/` CSV, and
`render_theory_figures.py` before changing figures or
theory claims. The four new plot sets include two theoretical
unit-coefficient **work counts** (never claim machine time),
one controlled isolated 48-row n64/d1/BIC timing illustration,
and one real NGSIM jerk-proxy vehicle-position training/heldout
illustration (d3 training-only mean, GCV S=.4; separately appended
local polynomial forecast). The large theoretical picture is
**criterion-dependent**: dense spectral SVD can amortize scalar
scores on many S candidates, but exact CV can favor banded
Cholesky with selected inversion for large n and small d.
Do not conclude a universal optimal method, mix runtimes from
different contention, rerun archived full grids unnecessarily,
or publish an implied PLS-native forecast. Preserve
the third NGSIM paper's original FHWA attribution/CC BY-SA
3.0 source. Do not merge concurrent branches without consent.


Read README.md, this file, paper/benchmarks/README.md,
paper/benchmarks/experiment005/README.md, source modules, and tests
before editing. Existing numerical decisions and archived results are
authoritative. Preserve all experiment artifacts, metadata and manuscript
figures in Git; never invent or overwrite measured timings.

## Non-negotiable scientific contracts

- PLS objective: ||y-tau||^2 + lambda ||D_d tau - mu 1||^2.
- For fixed mu, A = I + lambda D_d.T D_d is SPD at finite lambda>=0.
- Guerrero's normalized smoothness coordinate depends only on n,d,lambda,
  not on y or fixed mu; preserve spectral S and inversion.
- The default fit-only method remains full SVD with shift-free reconstruction.
- New structured backends calculate trends only; selection and EDF remain
  spectral until separately validated equivalent criterion implementations exist.
- A fast incorrect, incomplete, or nonconverged result cannot win a timing
  comparison. Failed and optional-dependency cases must be retained.
- CHOLMOD/scikit-sparse is optional; SciPy SuperLU is not Cholesky.

## Concurrent agent workflow

Work on your own branch. Preserve other agents' branches, worktrees, PRs
and experiments. Name experiments sequentially as experiment001,
experiment002, etc. Include rationale, commands, seeds, actual outputs,
machine environment, findings and next steps. Never merge unrelated PRs.
Commit/push scripts, raw benchmark data, figures, numeric QA, and handoffs.
Use Git LFS or documented storage for oversized outputs and never commit secrets.

## Experiment005 handoff

See paper/benchmarks/experiment005/README.md for the new sparse,
banded-LU and PCG parity benchmark and run presets. Python tests:

    python -m pytest tests/test_experiment005_structured_solvers.py -q
    python paper/benchmarks/experiment005/run.py --preset smoke

Large timing presets are manual on a designated machine; CI does not
establish universal performance rankings. See AI_HANDOFF.md for status.


## Experiment006 repository-first rules

For any experiment006 work first inspect README.md, this AGENTS.md,
AI_HANDOFF.md, paper/benchmarks/experiment006/README.md, actual source,
tests and current draft PR #95. Preserve all previous experiments.
Keep source, numerical validation, full-factorial manifest and measured
results in Git. Use independent branches/worktrees for Windows runs.
The primary outcomes are computation time, memory, exactness and
failure status. No trend RMSE claims. The three implemented complete
criterion pipelines must not be conflated with Experiment005 fit-only
solvers; missing methods remain explicitly not implemented. High-order
nonzero-mu regimes and S=1 require independent numerical auditing.
Never merge without explicit user authorization.

## Experiment006 hybrid scientific contract (latest)

Six hybrid sparse/iterative plus banded selected-inverse diagnostic
pipelines have been added to the Experiment006 runner. Compare their
full measured cost including every factorization, not just their trend
fit time. Check tests/test_experiment006_hybrid_criteria.py before
interpreting speed rankings. No unrecorded timing or numerical results.


## Experiment007 — observed-difference mean frontier

Experiment007 independently measures mu='data'=mean(D_d y), never
manually assigned an arbitrary mu. It keeps mu=0 as a control,
records synthetic latent-trend mean(D_d tau_true) only as an oracle
diagnostic, and does not use this oracle for fitting. The d<=4
versus d>=5 switch was a small-n guard, not an optimal policy.
Review experiment007/README.md and tests before changing any
backend policy. Separate fit-only results from whole-criterion
CV/GCV/BIC/AICc/MLE costs; no invalid QA cell may be ranked.


## Experiment008 complete-criterion timing factorial

The user requested computation-time research ONLY, not RMSE:
n=64/128/256/512/1024/16384/131072, all d=1..6, mu zero
versus actual observed-difference mean mu='data', fixed nonzero
reference as a control, two amplitudes, CV/GCV/BIC/AICc/MLE,
four S grids M=100/1000/10000/100000 INCLUDING exact S=1,
all four one/multiple S x one/multiple series workloads,
direct_s versus pretranslated mapped_lambda, and naive explicit
dense inverse versus actual complete-criterion solvers/hybrids.

Research source and metadata:
paper/benchmarks/experiment008/{README.md,run_batches.py}.
Windows runner action: .github/workflows/experiment008-full-factorial.yml
and large-series action .github/workflows/experiment008-large-series.yml.
Use existing nonadmin conda env 'trendestimation' (no installations).
The compressed full Cartesian manifest is a PLAN, not fabricated
measurements. Actual time rows, failures and ineligibilities must
be kept distinct and pushed to results/experiment008-* branches.

Experiment008 opts into conditional plug-in mu='data' criteria for
computation timing. It is NOT fully refitted LOOCV or a new statistical
definition. The old main API behavior remains unchanged without the
explicit conditional_data_mu=True keyword in run_slice.
Never claim naive inverse at n=131072 is a feasible comparison:
one dense float64 n-by-n matrix is 128 GiB, before factorization.
Do not merge until actual results, numerical checks and CI are verified.


## Experiment009 n,d solver cost-crossover theory

Research branch research/experiment009-cost-crossover-surface;
PR #99. Source, frozen exact Windows empirical data, tests and
mathematical theory: paper/benchmarks/experiment009/. Theory is a
FAMILY of n,d boundaries indexed by candidate count M, series
count R and criterion C. Never identify a universal d cutoff.
Do NOT train a full-criterion cost model with fit-only times:
complete spectral fitted trends cost O(n^2) PER candidate, while
scalar global spectral scores can be O(n) per candidate after
setup; ordinary CV can require O(n^2). Experiment007 Cholesky
does NOT factor-cache across series; Experiment008 does when
budget permits. Experiment008 n<=512 cold setup includes a
COMMON dense spectral S->lambda mapper for both backends.
All reported predictions require machine-specific calibration,
numerical validity and dense-memory gating. Holdout results are
single-class and cannot certify the switch. Do NOT change
production default or merge without authorization.


## Final Computational Statistics engineering evidence (2026-11-03)

The Springer manuscript entrypoint is paper/main.tex, NOT the SNCS
or Elsevier CAS companion. It includes the 48 measured n64/d1/BIC
rows from two independent GitHub result-branch commits, with source
data and QA at paper/benchmarks/experiment010/publication_evidence/.
SVD/naive ran in an 8-worker pool; the CHOLMOD hybrid backfill used
one process. Do not interpret their elapsed seconds as a controlled
relative-performance ranking. CHOLMOD hybrid includes separate banded
selected-inverse diagnostics, not just a sparse factorization.
For controlled runtimes, rerun all three on the same machine in one
batch with Workers=1. Setting Workers=8 on just one method-case
launches only one subprocess. Never silently rewrite archived
source data, inflate selected-score parity into high-precision
accuracy certification, or mix with the historical full-factorial
Windows datasets.

## Mainline CHOLMOD 0.5 compatibility (2026-11-03)

Read notes/scikit_sparse_v05_windows.md when touching sparse Cholesky.
The user verified real CHOLMOD fit parity on Windows (maximum difference
1.2948756650255078e-13 at n64/d2/lambda2/mu0.15) and passed 110
targeted tests. Modern scikit-sparse requires cho_factor(csc_array(A))
followed by .solve(rhs); keep old Factor.solve_A() compatibility.
Never substitute SuperLU silently; keep large-run score/timing claims
separate from single-fit validation.


## Paper B theoretical CSDA manuscript (November 2026)

The active dedicated branch is paper/csda-computational-theory.
Read paper/csda-computational-costs/THEORY_HANDOFF.md before editing.
Paper B is mathematical computational complexity, NOT an end-to-end
Windows timing-paper claim. Current main.tex includes foundations,
algorithms, structured_criteria, amortized_frontier and
theory_discussion only. All prior empirical sections, historical CSVs,
AwesomeFigures and result branches are retained but excluded from the
theory article. The analytical identity
logdet(C_lambda)=logdet(A_lambda)-(n-d)log(lambda)-logdet(D_d D_d.T)
and its quadratic objective equality are verified on deterministic
small cases by paper/csda-computational-costs/verify_theory.py.
A new .github/workflows/csda-computational-theory.yml compiles the
exact Elsevier CAS class, without rerunning computational benchmarks.
Do not introduce a runtime ranking from mixed-concurrency evidence.
The new matched one-worker Experiment010 n64/d1/BIC run is archived
in the user's results/...20261103T222938857Z-shard0-offset20 branch;
use it for the SEPARATE Springer implementation paper. Keep theory
claims qualified against Weinert 2007, Biessy 2026 and
Erisman--Tinney 1975; do not claim algorithmic novelty for their work.
Do not merge a Paper B PR without explicit authorization.

## Historical Experiment010 runner handoff (not the active Experiment011 schedule)

## Experiment010 — multi-backend feasible runtime frontier (draft research plan)

Read paper/benchmarks/experiment010/README.md before new computational
benchmark work. Compare all ten complete-criterion Experiment006/008
pipelines, separately identifying composite guarded policy versus actual
solver, across mu=0, observed-difference mu='data', and fixed nonzero
mu=c. Use *identical S candidate grids*, including analytic S=1, for
both direct-S and once-pretranslated lambda policies. Include every
mapping, factorization, diagnostic and cache cost. Fit-only timing is
not an honest complete criterion comparison. Rank only memory-feasible,
installed, numerically certified pipelines; record failures and retry
an independently validated next-best method. Validate machine-specific
theoretical cost rankings on held-out empirically measured boundary cases.
This is a design protocol, NOT an implemented dispatcher or completed
Experiment010 benchmark. Do not change the library's default policy.


### Experiment010 mathematical scoring audit after first Windows run

First university VM run #41586066141 succeeded (smoke and pilot), yielding
420 + 720 measured status=ok timing rows. The pilot's 104 selected-score
disagreements included 100 for n64,d5,mu='data',MLE and 4 for n64,d6,
mu=0.15,CV. Read notes/experiment010_mle_normalization_audit.md BEFORE
ranking MLE methods. The old banded/hybrid/naive experimental MLE finite
lambda scores omitted logdet(D_d D_d.T), unlike spectral MLE and the exact
S=1 endpoint. Corrected on PR #100 using an O(d) analytic log-gamma
formula; keep original immutable result branches as PRE-correction evidence.
Use fresh measurements/tests and high-precision accuracy certificates
before claiming reliable winners or updating the CSDA manuscript.


## Experiment010 full-grid execution (2026-11-03)

Current independent branch research/experiment010-comprehensive-grid
is based on draft PR #100; it does NOT change PR #100 and must NOT be
merged without authorization. Read paper/benchmarks/experiment010/
COMPREHENSIVE_GRID.md. The 403200-cell feasibility DESIGN is archived
at results/experiment010-41647428485-a1-comprehensive-plan.
The first bounded actual measurement action #41647428485 runs
shards 0..3 of 16, each with at most 40 method-case attempts;
completion and results must be verified separately.
Preserve correct source SHA, complete raw timing and failure
logs, machine fingerprint and independent numerical certificates.
Resource-ineligible-all-workloads is an explicit status, never
a measured zero-second winner. A complete manifest does not
mean that the full feasible experiment has run.
The user declined further cost-prediction and fallback-regret
research for the current manuscript. Scope = accuracy and
measured time of ten existing complete-criterion pipelines.


## Experiment010 uncapped manual VM protocol (2026-11-03)

The user requested reruns WITHOUT artificial per-method runtime
timeouts or estimated-work exclusions. Source branch:
research/experiment010-uncapped-checkpointed (draft PR #103
stacked on PR #101). Read
paper/benchmarks/experiment010/UNCAPPED_LOCAL.md for the exact
PowerShell worktree/conda commands and immutable result-archive
script. The `--no-time-limit` option disables both per-method
and whole-batch time thresholds and uses unlimited estimated-work
budget. It does NOT bypass 2 GiB default dense-memory safety,
any numerical criteria, or actual OS/VM interruption. A small
`--max-method-attempts` is a checkpoint size, NOT a timeout.
Preserve real per-row times, numerical failures, and stderr logs,
including incomplete interrupted attempts. Never claim that
local runs have executed unless the corresponding results branches
exist and have been inspected.


## Experiment010 VM parallel local work (2026-11-03)

The user's 32-logical-processor Windows VM was bottlenecked by
sequential method subprocesses. The independent branch
research/experiment010-parallel-local (draft PR #104 stacked on
#103) adds `paper/benchmarks/experiment010/run_parallel.py` and
`-Workers 8` in `run_uncapped_local.ps1`. Follow
`paper/benchmarks/experiment010/PARALLEL_LOCAL.md` precisely.
Each method runs in its own process at one BLAS thread. The main
process is the sole atomic method-ledger writer and records all
numerical failures, timeout absence, resource exclusions, and
separate logs; final raw outputs are committed and pushed to a
unique branch. Eight workers is a conservative start; 32 logical
processors does not imply 32 safe concurrent processes. The default
RAM reservation is 2 GiB x 8 workers = 16 GiB; this is a scheduling
budget, not actual operating-system memory enforcement. Parallel
elapsed times involve CPU/resource contention and must not be
pooled as isolated serial latencies. Do not overwrite running
serial shard0 offset10 outputs or run duplicate case IDs.
Do not merge this stacked draft PR without authorization.


## Experiment010: Windows locked-CSV checkpoint and parallel safety

The manually completed shard0 offset10 batch archived all 10
method subprocess outputs despite final `PermissionError
[WinError 5]` replacing `method_attempts.tmp` to CSV. Archive:
results/experiment010-uncapped-PCAG103A-08-20261103T155726693Z-shard0-offset10.
It lacks batch_summary.json; both archived ledgers show all ten
completed subprocesses, with 0 valid rows for optional CHOLMOD.
The next correct shard0 cursor is **20**; never rerun offset10.
Source branch research/experiment010-parallel-local now retries
transient Windows locked-ledger replacement with backoff, preserves
unique recovery CSV if replacement remains denied, and adds
regression tests simulating this error. The parallel batch summary
identifies the effective ledger path. Read PARALLEL_LOCAL.md before
running. Keep source and archives distinct; do not merge.


## Experiment010 focused three-method large campaign (2026-11-03)

The user explicitly requests `naive_inverse`, `spectral_svd`,
`sparse_cholesky_banded_trace` ONLY for the upcoming large numerical
experiment. Read `paper/benchmarks/experiment010/FOCUSED_THREE.md`.
The 8-worker uncapped parallel n64/d1/BIC/high-amplitude/
mu=data/M100000 result batch at shard0 offset20 finished and is
archived at
results/experiment010-uncapped-PCAG103A-08-20261103T165925192Z-shard0-offset20.
It measured 144 valid score-parity-only rows; eight setup failure
rows belong to optional CHOLMOD (sparse Cholesky has no valid
numeric timing). Workload wall time was 1109.3s, with strong
parallel resource contention. No independent 85-digit accuracy
certificate is established. Next original ten-method shard0
cursor is **30**; do not repeat offsets 20–29.

The new independent research/experiment010-focused-three branch
keeps all ten methods and historical results intact but selects
only the requested three at launch. Nonselected full-design
positions get explicit `method_not_selected` ledger/manifest status.
Missing CHOLMOD is preflight `dependency_unavailable`, not a
zero-second success. The original ten-method shard cursor is
unchanged for conflict-free resumption. Dense naive/SVD also remain
RAM-infeasible at very large n. DO NOT merge other agent branches
or claim a genuine three-method comparison where one is missing.


## Experiment010 scikit-sparse 0.5 compatibility (2026-11-03)

The Windows Conda optional `scikit-sparse` install now imports,
but a user-supplied legacy `cholesky(A)(b)` smoke command fails
with `TypeError: 'tuple' object is not callable` due to
scikit-sparse 0.5's revised API. Correct public call:
`cho_factor(csc_array(A)).solve(b)`. Branch
research/experiment010-cholmod-v05-compat (stacked on #105)
explicitly uses SciPy CSC arrays for modern CHOLMOD while
preserving old 0.4 `Factor.solve_A`; a functional tiny PLS parity
preflight prevents unverified long benchmark attempts. Read
paper/benchmarks/experiment010/FOCUSED_THREE.md.
Do not claim the actual Windows installed build passed the solver
tests until its real VM output is archived. Never rerun previously
archived naive/SVD results just because optional CHOLMOD was installed.
