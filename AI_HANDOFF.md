**Second repository consolidation (2026-12-12):** PRs #182 (Part I numerical narrative and float placement) and #184 (Part I.2 development pilot) are merged by author request. Part I retains the validated 14-page source-matched PDF from PC08 run #48945043820. Part I.2 Experiment011 is a bounded development pilot only; full campaign and confirmation are not authorized by this merge. Standalone Experiment012 technical note and historical float-review images were imported verbatim. All historical branch snapshots are indexed in `paper/archives/branch-cleanup/README.md`; use immutable commit URLs after deletion. No numerical experiment rerun or submission in this consolidation.

**Experiment012/013 integration (2026-12-11):** PR #180 was retargeted to main. The two distinct studies originally shared Experiment012; the naive-inversion pilot and successful five-backend PC08 extension retain Experiment012, while the paired linear-trend illustration is now Experiment013. Experiment012 publication results and source-matched PDF are imported verbatim from archive commit 5413258a42c832435b1d893a16a28a95f451868c, PC08 run #48930036678, source d1ae72d2f859188e49df094d1fee7523b9613601. The run reports 120 searches, 108 validated searches, 11,988/12,000 scores completed and 2,400/2,400 inverse-map targets validated. Experiment013 retains the committed reference CSV, original algorithm, and candidate TeX; full generated series and figure still require reproduction and archival before incorporating its text into the canonical manuscript. Both criteria select d=2, s=1 in the single local realization; no general forecasting claim. No prior experiment rerun, new compilation, or journal submission as part of this integration.

**Repository consolidation (2026-12-11):** PRs #174, #176, #177 and #178 are merged. See [branch archive inventory](paper/archives/branch-cleanup/README.md) for the immutable original branch tips and the exact archived PR #174 files. Historical build results and upstream release variants were integrated into main's commit ancestry, not substituted for active sources. Experiment012's pilot is on main, but its branch advanced concurrently and has a live publication/build workflow; re-audit its latest head and preserve source-matched outputs before deleting it. No new experiment or journal submission was performed by the cleanup. Do not delete any branch that has new commits or active workflows.

**Experiment009 completed:** [PCAG103A-08 run #48686534835](https://github.com/heri-espino/trendestimation/actions/runs/48686534835) succeeded from source faf955051fa7377e07aebd3f7c4e51e1e1ecb923. Immutable results: [archive](https://github.com/heri-espino/trendestimation/tree/results/csda-I-experiment009-pc08-48686534835-a1/paper/csda-numerical-methods-for-cv-I/experiments/experiment009/outputs), commit 2d5fd4f9111be052efc599ddf50c79b996a8c618. All 192 selected fits/scores pass same-penalty SVD parity (maximum relative fit error 2.362e-8, scaled score error 4.018e-9), but only 168 searches are fully numerically valid. All 24 Banded searches at n=256,512 have partial_domain status. Of 7746 unique score attempts, 48 fail KKT (range 1.318e-7 to 1.221e-5; threshold unchanged 1e-7). Every returned valid selected score is at least as low as its frozen 1000-point diagnostic; maximum absolute relative gap 0.00026793%. This is not global certification. Right-only bounded Brent has the lowest median elapsed time in every displayed size/criterion cell in this run. At n=512 CV: Right 40.40 ms Brent and 45.77 ms Newton; Banded 117.22 and 331.46 ms (partial-domain, not fully validated comparisons). Banded finite-difference Newton charges all score probes; spectral Newton counts derivative evaluations separately. Banded recurrence is Python, not a universal performance ranking. The paper remains at completed Experiment008; Experiment009 is archived separately pending editorial choice. No merge authorized.

**Experiment009 adaptive-backend diagnostic:** Author requests a direct comparison of adaptive selection with Banded Cholesky and spectral backends, following completed Experiment008. See `paper/csda-numerical-methods-for-cv-I/experiments/experiment009/README.md`. The independent run uses 20 common finite log-penalty scan points, bounded Brent and safeguarded Newton (analytic spectral vs finite-difference Banded), unchanged KKT checks and selected-fit parity. Failed domain evaluations are retained and labelled partial. Do not interpret them as complete valid searches. Experiment008 and the compiled paper are preserved; do not merge without authorization.

**Banded partial-runtime publication revision completed (2026-12-10):** PCAG103A-08 (runner ID 21) workflow [#48673884822](https://github.com/heri-espino/trendestimation/actions/runs/48673884822) succeeded from source commit 157d276ffd8d3e635df2ab46e630891e57674b92. Immutable source-matched outputs are on results/csda-I-publication-n512-pc08-48673884822-a1 (archive commit 95e67766d0a8f3aa36fdb4b60b1c4bd36f1caea7). The main PDF is 16 pages, 615,824 bytes, SHA-256 5561B9562D2C106237ADAFFBD96F944D7ABA3E49409BBDF973346544E192564A; the 7-page Supplement is 180,306 bytes, SHA-256 806D800D8C7A4435DC579D6488681875CD3D4EB121EE1BB58EE716EE6D62FEB7. STIX fonts are embedded, no unresolved citations/references remain, and both hard column-margin checks pass. A pre-existing 123.627 pt overfull box at the main title block (maketitle, line 81) remains; no body paragraph exceeds the 0.5 pt threshold.

The publication range remains n=64,128,256,512. All Banded partial times are now retained with asterisks in the 40- and 1000-candidate timing tables and figures; the violin/box plot includes the 40-grid partial observations. The Supplement reports every failed run's elapsed time, failure index, completed candidate count and KKT backward error. Experiment007 replayed only the 12 publication-scope failed 40-grid Banded cases because Experiment005's original exception records did not retain elapsed time. These are instrumented replay times, not original Experiment005 wall times. Experiment006's 1000-grid elapsed-to-failure values are taken directly from its frozen raw records. No full experiment was rerun and no tolerance was changed.

40-grid median Banded partial times (ms): n=256 CV 57.36, GCV 41.62; n=512 CV 97.25, GCV 71.83. Corresponding first-score latencies (ms): 2.16, 1.81, 4.13, 3.39. The 40-grid KKT backward-error range is 1.318e-7 to 2.547e-7. Failures occur at candidate 40/40 for n=256 (39 completed) and 35/40 for n=512 (34 completed).

1000-grid median Banded partial times (ms): n=256 CV 1411.45, GCV 1044.35; n=512 CV 2447.09, GCV 1793.00. First-score latencies (ms): 2.21, 1.83, 4.24, 3.46. The KKT backward-error range is 1.009e-7 to 1.093e-7. Failures occur at candidates 984 or 986 for n=256 (983 or 985 completed) and candidate 857 for n=512 (856 completed). The unchanged KKT threshold is 1e-7.

The line-plot x axes now show only 64, 128, 256 and 512; asterisks appear on partial-search panels, not on first-score-only panels. The violin/box plot marks the partial Banded groups. The source branch PR #176 remains open and unmerged. Do not rerun Experiments005/006; Experiment007 is the targeted timing replay. Do not merge or submit without author authorization.

**CSDA Part II (new weighted manuscript):** `paper/csda-numerical-methods-for-cv-II/` is a distinct companion study with precision construction, raw/weighted CV, covariance-aware SURE, and paired synthetic experiments. Its source-matched 7-page PDF was compiled on PCAG103A-08 in [run #48442721438](https://github.com/heri-espino/trendestimation/actions/runs/48442721438) from source `c05af1f1df06a3c51fa9a52c9c7412567f604171` (SHA-256 `3603DA04BC2AE7D3CF3D2B7775FE0E6CDA209993B37358EC6D6845126973BA7B`). STIXGeneral/STIXMath are embedded; hard column-margin and cross-reference checks passed. Experiment001–003 outputs remain frozen; no experiment was rerun. This is a research draft, not a journal submission.

**CSDA Part I author declarations, AI-assisted software disclosure, and source-matched build (2026-12-09):** `paper/csda-numerical-methods-for-cv-I/sections/focused_declarations.tex` uses Elsevier-style headings: `CRediT authorship contribution statement`, `Funding`, `Declaration of competing interest`, `Data availability`, and `Declaration of generative AI and AI-assisted technologies in the manuscript preparation process`. The AI declaration covers manuscript preparation and selected coding assistance; the corresponding Methods disclosure is in `sections/focused_spectral.tex`. Historical model versions for the coding interactions were not consistently retained, and that limitation is stated rather than guessed. PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from manuscript source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13-page PDF, 502,987 bytes, SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral and STIXMath are embedded; the column-margin check passed with no overfull body paragraphs above 0.5 pt; no unresolved references or citations were reported. PDF and diagnostics are preserved on `results/csda-I-right-only-pc08-48438932637-a1`. No experiment was rerun. Funding, individual CRediT roles, and competing-interest statements remain pending confirmation by both authors; do not submit until confirmed. Part II PR #169 remains separate and unchanged.

**CSDA Part I Experiment003 and final source-matched build (2026-12-09):** The seed-32 experiment uses polynomial degree p=0,...,5 and PLS difference order q=p+1, with 64 training observations and seven held-out points ending at x≈6.981 (display axis x=7). PCAG103A-08 run #48431175153 generated the actual-data AwesomeFigures dashboard (observations as dots and continuous degree-matched continuations) and passed eight numerical/output tests; experiment source SHA 349949bd8418a92f30760a3d6ebbf674ae831543, results archive results/csda-I-experiment003-pc08-48431175153-a1. The corrected abstract was compiled separately from frozen experiment outputs on PCAG103A-08 in run #48433185260: 13 pages, embedded STIXGeneral/STIXMath, PDF SHA-256 338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615, source SHA a772875ccd5a9353abad5fc1c1eb682d50067fdd, build archive results/csda-I-right-only-pc08-48433185260-a1. CV selects p=5 at s=1; p=3 has the lowest seven-step held-out signal RMSE 0.0596 in this single realization. Forecast errors remain evaluation-only. Experiment001/002 and the separate weighted Part II remain unchanged.

The experiment uses 64 training observations, seed 32, noise SD 0.4, mu=0, a final-window size of 8 and seven future samples. It preserves the first seven holdout observations from Experiment002 exactly. The maximum-smoothness fits were checked to satisfy q-th differences equal to zero; the seven-step continuation tests verify exact degree p. See the Experiment003 README, manifest and REPRODUCIBILITY.md. PR #171 was merged into main as c51f268afee2f8813d37e6bfdad1c872f337d0fd; Part II PR #169 remains separate and unmerged.

**2026-12-09 CSDA Part I source-matched release:** PR #170 now contains the 13-page compact manuscript *Spectral Methods for Smoothing Parameter Selection in Penalized Least Squares*. PCAG103A-08 build #48423311607 passed, with PDF SHA-256 196408832208f2e9038dd976ae24e8004d10d3ad9b37ba66d5834c70c024b646 and embedded STIX fonts. Experiment002 run #48423092653 passed seven tests and archived d=0,...,5, 17-step forecasts to x=8; Experiment001 remains unchanged. The final dashboard uses observation dots and continuous marker-free fits. PR #170 was merged into main as f0af7be. Part II PR #169 remains open and separate; do not merge it or alter the advanced weighted manuscript without authorization.

**CV refinement extension (2026-12-09):** See [notes/cv_refinement_methods.md](notes/cv_refinement_methods.md) for optional CV-only Newton, secant, bisection, Brent and L-BFGS-B methods, unchanged defaults and test instructions. No new benchmark or global-optimality claim.

**2026-12-08 CSDA split provenance (historical):** The original 24-page unweighted, direct-SVD numerical manuscript was restored under paper/csda-numerical-methods-for-cv-I/. The 2026-12-09 compact Part I evolution and Experiment002 results are recorded above and in paper/CSDA_NUMERICAL_SPLIT.md. The advanced weighted manuscript remains unchanged.

**Integrated Paper C source-matched release (2026-11-22):** [Actions #45088143254](https://github.com/heri-espino/trendestimation/actions/runs/45088143254) compiled the combined manuscript on PCAG103A-08 as **17 pages, 908993 bytes**, PDF SHA-256 `9a41b321d80a79621ee54dac5fa82bb88c82c76982dd6147ae10d7517348f8a5`; all scoped numerical identity tests passed. [Immutable complete build log/PDF/source fingerprints](https://github.com/heri-espino/trendestimation/tree/results/paper-c-integrated-precision-45088143254-a1/paper/builds/paper-c-integrated-precision-45088143254-a1). Its canonical 16-file checksum ledger has been regenerated using Git LF source bytes and passed to repository CI for final confirmation. Original 17-page PR #152 and 16-page PR #156 PDFs, Figure Atlas and all experiments are retained. No new simulation, independent true NGSIM jerk, validated interval coverage, journal submission or new page-by-page visual review is claimed.

**2026-11-22 cross-paper precision-matrix editorial update (source only):** The three active manuscripts now have differentiated interpretations of the Gaussian fixed-reference PLS precision decomposition, normalized Theil--Guerrero trace, and (for Paper C) physical third-difference jerk covariance. Read [paper/PRECISION_MATRIX_CROSS_MANUSCRIPT_2026-11-22.md](paper/PRECISION_MATRIX_CROSS_MANUSCRIPT_2026-11-22.md) for primary-source pages, derivation, regression test, frozen-science restrictions, Paper C PR #152 overlap and the pending source-matched PDF rebuild. No new benchmark, simulation, build or submission is implied by these TeX commits.


**Experiment013 AICc follow-up (2026-11-20):** Source-backed Windows small-run 100-seed archive is `results/experiment013-experiment013_small_20261120_152655_6460` (45,000 rows; 34,500 ok, 4,500 resource skips, 6,000 AICc-only numeric failures). AICc returns +inf by documented contract at inadmissible penalty candidates; the Experiment013 runner mistakenly stopped all subsequent evaluations. The fix records finite/undefined counts, continues after +inf without redefining AICc, and enables `-Criteria aicc` in the Win11 launcher for a source-versioned repair run. Original results branch and mainline statistical engine unchanged. No VM repair run, medium/large phases, revised figures or Springer PDF yet.

**Springer Experiment013 (2026-11-19):** A new non-overwriting, full coverage 100-seed timing protocol explicitly includes d=2 across n=32..2048; methods naive inverse/banded Cholesky/SVD; CV/GCV/MLE/AICc/BIC and M=10/100/1000/10000, plus M=1 for first-use accounting. Source, tests and Windows PowerShell launcher: `paper/benchmarks/experiment013/`. User may execute stages on PCAG103A-08 and automatically push raw results to unique results branches. This is an unexecuted protocol, not measured homogeneous data; preserve historical 97-seed publications, existing MLE conventions, failure masks and separate normalized-S coordinate design. Await real raw measurements before updating Springer figures/PDF.

**Springer 100-seed continuation:** The existing 97-seed Experiment011 results remain frozen. Read `paper/benchmarks/experiment012/README.md` and `paper/benchmarks/experiment011/complete_100_seeds.py` for the independently seeded naive/Cholesky/SVD amortization design and three additional original-case seed indices. Measurements require an explicit PC08 Windows workflow dispatch; do not claim a 100-seed result until those records are verified.

**Paper C primary-source forecasting correction (2026-11-07):** The original
Guerrero (2007) PLS paper has now been checked visually (printed
pp. 1228, 1233). It **already gives nonzero-$\mu$ trend-forecasting
formulas for $d=1,2$ and applies estimated $\mu$ to GDP forecasts**.
Do not claim the first PLS-based trend forecast or first forecast with
estimated nonzero $\mu$. A 2020 pollutant-forecasting application
uses $d=2,\mu=0$, and Python `pybaselines` already implements
Whittaker smoothing (though not established to implement all our
features). The specific $d=3$ vehicle reference-jerk application,
last-25-point local continuation and held-out comparison remain a
hypothesis of distinctive applied contribution. Detailed page-level
findings, equations, software comparison and links are in
[the primary-source note](paper/ngsim-jerk-case-study/notes/papers/guerrero_2007_forecasting_primary_source.md).
No NGSIM code, outcomes or figures were changed by this finding.

**LATEST three-manuscript mainline integration (2026-11-14):** [paper/LATEST_PAPERS.md](paper/LATEST_PAPERS.md) links the current compiled Springer Computational Statistics (19pp, AwesomeFigures 9+33 atlas), unified CSDA theoretical manuscript, and Paper C (14pp, AwesomeFigures 12-page atlas). Springer #124/#126, CSDA #129/#134 and the Paper C scientific-review/atlas branch are integrated without changing numeric studies or dropping existing mainline paper materials. Source PDF evidence: PC08 Springer #43630631770, Paper C #43631207424. Preserve historical alternate Paper C #132 independently; manuscript is a research draft, not submitted.

**LATEST Springer KKT numerical-methodology revision (2026-11-10; supersedes older PDF links below):** The canonical Springer `paper/main.tex` in draft [PR #126](https://github.com/heri-espino/trendestimation/pull/126) now rigorously derives the unconstrained first-order optimality equation from PLS, explains source-actual banded factorization -> solve -> residual check -> selected inverse/criterion pipeline, compares the implementation's scaled optimality residual to conventional normwise linear-system backward error, justifies residual-based acceptance with verified references (Boyd--Vandenberghe 2004; Higham 2002; Golub--Van Loan 2013; Stellato et al. 2020), and keeps the 1e-7 tolerance explicitly implementation-specific. A new vector figure, from the unchanged frozen tensor, shows exactly 9096 rejected banded method-level rows (CV 3384, GCV 4160, MLE 1552; median 1.4078566e-7) without inventing accepted-residual values. Algebraic regression suite **10/10 passed**. The **NEW 19-page Springer PDF** was freshly compiled on the correct PC08 Windows runner in successful [Actions 42769877846](https://github.com/heri-espino/trendestimation/actions/runs/42769877846), source SHA `15349249c1f5bcf518a5e4fd0eabbdc9c79cb28e`, PDF SHA-256 `69e5dc84936e1c7a6db4690373cc982baa1e26d5afc614f8006dfa2525751c29`, 808912 bytes, archived under [artifacts/springer-empirical-pc08-42769877846](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42769877846). No TeX errors, unresolved references or overfull boxes; all 19 pages extracted/rendered and visually inspected. Exact source-backed figures/QA: [kkt001/FINAL_VERIFICATION.md](paper/benchmarks/experiment011/pc08_empirical/kkt001/FINAL_VERIFICATION.md). No benchmark rerun, source tolerance change, raw data modification, merge, or journal submission. Draft PR #126 remains unmerged, stacked on #124; author declarations still require confirmation.

**CURRENT Springer manuscript (Nov 9, 2026; supersedes older PDF links):** The requested complete figure/table redesign has been integrated in canonical `paper/main.tex`: eight revised vector figures (stacked method-color reliability and cost allocations; matched violin/box/seed distributions; paired full-grid numerical completion; high-order failure mechanisms; single-versus-grid crossover; memory-policy scaling) and three new scientific tables (geometric means and independent-seed CIs plus median/IQR; comment-classified KKT/inversion failures; nine-grid completion counts). All derive from the frozen, hashed Experiment011 tensor; **no new benchmark**. [Successful visual generation #42719614790](https://github.com/heri-espino/trendestimation/actions/runs/42719614790) published archive branch `results/experiment011-visualization001-42719614790`. [Successful final PDF build #42720035896](https://github.com/heri-espino/trendestimation/actions/runs/42720035896) is archived at `artifacts/springer-empirical-pc08-42720035896/paper/builds/pc08/springer-empirical-42720035896/springer.pdf`, source SHA `632a32300435348c3af1c351273d760f8da66f7a`, PDF SHA-256 `d2a91de05c4399560efab435804ade3373900d2f39c18be18374452054b84044`, 702329 bytes, 16 pages. 7 numerical ingestion tests passed, no LaTeX errors/undefined refs/overfull boxes, and all 16 pages rendered and inspected. Details: [visualization001/FINAL_VERIFICATION.md](paper/benchmarks/experiment011/pc08_empirical/visualization001/FINAL_VERIFICATION.md). The journal's conditional recommendation of spectral SVD for repeated, memory-feasible complete-criterion searches is unchanged; retained KKT and mapping caveats. Unverified authorship declarations require confirmation. Draft PR #126 remains **open/unmerged** and stacked on unmerged handoff PR #124. Do not merge or submit without authorization.

**LATEST Springer journal-language revision (2026-11-09; supersedes all earlier PDF pointers):** The manuscript in [draft PR #126](https://github.com/heri-espino/trendestimation/pull/126) has been academically rewritten to recommend spectral SVD as the **conditional preferred default for repeated, complete-criterion PLS smoothing-parameter selection**, subject to numerical validation and dense memory feasibility. The title/abstract/introduction/theory/computational design/results/reliability/discussion/conclusions and all captions are formalized; public-facing figure 2 and Table 1 use mathematical configurations rather than internal case names; the memory figure's internal study labels are removed. Original data and original detailed failure masks remain unchanged. Source-linked journal-facing figure/table: [publication001](paper/benchmarks/experiment011/pc08_empirical/publication001/README.md) and [journal editorial verification](paper/benchmarks/experiment011/pc08_empirical/publication001/EDITORIAL_VERIFICATION.md). Successful publication figure PC08 run [42654092416](https://github.com/heri-espino/trendestimation/actions/runs/42654092416); successful corrected robustness plot PC08 run [42654215335](https://github.com/heri-espino/trendestimation/actions/runs/42654215335). **NEW journal revision compiled on PC08 run [42654369909](https://github.com/heri-espino/trendestimation/actions/runs/42654369909)**, exact source commit \`0579c831df81b821f1920358092c9b522511fbe1\`, 16 pages, 514672 bytes, SHA-256 \`462a4cfb82e4bb290d85e38034f1485ce0983460645d3f8729d2008cbae48745\`. The rebuilt PDF and build proof are permanently archived at [artifacts/springer-empirical-pc08-42654369909](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42654369909), path \`paper/builds/pc08/springer-empirical-42654369909/springer.pdf\`. Existing seven unit tests pass, final LaTeX pass has no undefined citations/references, errors or overfull boxes, and all 16 pages were downloaded, extracted, rendered and visually checked; text has no "pilot", "smoke", Experiment011 or GitHub Actions mentions. This version removed an **unverified proposed coauthor attribution** pending actual author agreement; no claim about coauthor exclusion is made. Verify actual author roster, corresponding email, funding/conflicts and original raw-data access before submitting. The draft PR remains unmerged and no numerical experiment was rerun.

**LATEST Springer empirical robustness/PDF certification (2026-11-09; supersedes older 11-page PDF records below):** In draft [PR #126](https://github.com/heri-espino/trendestimation/pull/126), the canonical Springer \`paper/main.tex\` now contains the explicitly requested Cholesky KKT/grid reliability, matched single-vs-grid speedups and memory-policy discussion, illustrated by four additional vector figures (Figs. 5–8). The frozen Experiment011 source shows 9096 banded post-solve KKT rejection rows; nine 97-seed families succeeded for single-candidate both methods and on full grid for SVD, but banded full grid failed; 6336 inversion-error rows involve both methods. All counts are correlated timing/status rows, not independent failure events or high-precision certificates. The source-code 2 GiB cap with 40n² SVD allowance versus 16n(d+1) for two band buffers is explicitly *not observed RAM*. Figures/CSV/JSON generator and outputs are archived on [results/experiment011-robustness001-pc08-42642807292](https://github.com/heri-espino/trendestimation/tree/results/experiment011-robustness001-pc08-42642807292), with successful [PC08 run 42642807292](https://github.com/heri-espino/trendestimation/actions/runs/42642807292). The **NEW 15-page compiled PDF** is on [artifacts/springer-empirical-pc08-42643291205](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42643291205), [successful PC08 build 42643291205](https://github.com/heri-espino/trendestimation/actions/runs/42643291205), SHA-256 aad05992ae19f4d5db9c7c2ec1e1a4fcc67bb086c3465a645b472b70a4a859a8, 529793 bytes. Seven tests passed, final TeX pass was free of undefined references/citations and overfull boxes, and all 15 pages and new figures were downloaded/rendered/visually reviewed. Read [robustness001/RESULTS.md](paper/benchmarks/experiment011/pc08_empirical/robustness001/RESULTS.md) and [robustness001/FINAL_VERIFICATION.md](paper/benchmarks/experiment011/pc08_empirical/robustness001/FINAL_VERIFICATION.md). Raw files untouched; no new campaign, merge, journal submission or author-approval claim.

**Experiment011 robustness001 augmentation (2026-11-09; latest):** User requested explicit Cholesky failure locations and diagrams. Read [robustness results](paper/benchmarks/experiment011/pc08_empirical/robustness001/RESULTS.md) and source [render.py](paper/benchmarks/experiment011/pc08_empirical/robustness001/render.py). Frozen, unchanged Experiment011 tensor shows **9096 banded post-solve KKT rejection timing rows** (the implementation threshold is 1e-7), **2112 banded and 4224 spectral inversion-error rows** and 970 work-budget skip rows (776 naive/194 spectral; *not* recorded OOM). Nine case families, each with 97 seed indices, have 100% single-candidate status completion for both backends, but 0% full-grid Cholesky completion versus 100% SVD full-grid completion. Large n=1024/2048/4096,d=4 shared smoothness-inversion failures preclude any universal SVD-success claim. The spectral evaluator does **not** apply the identical banded KKT test: acceptance success is not a comparable high-precision accuracy certificate. SVD 5×float64-dense-matrix memory allowance 40n² bytes versus approximately 16n(d+1) for two banded arrays, under the explicit 2GiB dense-memory policy; this figure is a *code-policy model*, not observed RAM. New Figs. 5–8 and derived CSV/JSON ledgers generated and archived on [results/experiment011-robustness001-pc08-42642807292](https://github.com/heri-espino/trendestimation/tree/results/experiment011-robustness001-pc08-42642807292) with [PC08 Action #42642807292](https://github.com/heri-espino/trendestimation/actions/runs/42642807292). The same draft manuscript PR [#126](https://github.com/heri-espino/trendestimation/pull/126) is open and unmerged, stacked on PR #124. Figures and prose are included in the canonical sn-jnl manuscript; a **new PDF compile is requested**, and the older PDF from #42638070663 remains historical. Do not merge, alter tolerances, or rerun large experiments.

**Open draft manuscript PR #126 (do not merge):** https://github.com/heri-espino/trendestimation/pull/126 . It is stacked on the still-open PR #124 handoff branch; retarget after integration/review, do not merge or submit without approval. The newly built PDF source revision and verified artifact remain unchanged by these documentation-only updates.

**Final Springer build certification (2026-11-09):** The rewritten empirical paper compiled successfully on PCAG103A-08 in [Actions #42638070663](https://github.com/heri-espino/trendestimation/actions/runs/42638070663), using source revision 41e876224db79b79684df7bd9bbcf3a9fa6acb8c. The **new 11-page PDF** (409,890 bytes, SHA-256 7027b90867aad9bbeb431e9a4c6cb23ec79c26092686c4ea89e3dce9f27fee44) and final TeX logs/proofs are permanently on [artifacts/springer-empirical-pc08-42638070663](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42638070663). Seven regression tests passed. The PDF was downloaded, SHA-256 verified, rendered as all 11 pages and visually inspected (including table, all figures, references). Final TeX pass has no unresolved refs/citations or overfull boxes. See [FINAL_VERIFICATION.md](paper/benchmarks/experiment011/pc08_empirical/FINAL_VERIFICATION.md) and [repaired derived evidence](https://github.com/heri-espino/trendestimation/tree/results/experiment011-springer-derived-42636962129). The manuscript remains **unmerged and unsubmitted** pending author/coauthor approval.

**Springer Experiment011 empirical update (2026-11-09; supersedes old pending raw-analysis statements below):** PC08 read-only preflight [42633415411](https://github.com/heri-espino/trendestimation/actions/runs/42633415411) verified the original 2813-job cumulative report and a matching same-disk backup checksum. The final audit reconstructed six origin stages and 92,679 sparse measured/masked cells, including 76,220 complete status-admissible rows; 57 process exits failed. Repaired case-specific CV/GCV figure (the first figure was incorrectly empty), all derived CSVs and claim ledger are archived in [results/experiment011-springer-derived-42636962129](https://github.com/heri-espino/trendestimation/tree/results/experiment011-springer-derived-42636962129), backed by [analysis run 42636962129](https://github.com/heri-espino/trendestimation/actions/runs/42636962129) and [archive recovery 42637443986](https://github.com/heri-espino/trendestimation/actions/runs/42637443986). Follow [pc08 empirical README](paper/benchmarks/experiment011/pc08_empirical/README.md). Three 24/1/12-worker phases are distinct, high-order full grids frequently fail, float64 score parity is not high precision, and raw data remain local. The canonical Springer article and tests are on paper/springer-empirical-tensor-pc08; source-level tests pass, final fresh compiled PDF and PR publication underway. Preserve separate CSDA/NGSIM projects. Do not rerun numerical experiments, merge or submit.

# AI_HANDOFF — latest

**Experiment011 completion update (2026-11-09):** The author reports **2813/2813 case-seed jobs recorded, remaining 0**, on the Windows VM. Read the [completed-campaign handoff](paper/benchmarks/experiment011/handoff/COMPLETION_HANDOFF.md) and [Springer analysis prompt](paper/benchmarks/experiment011/handoff/SPRINGER_ANALYSIS_AGENT_PROMPT.md) before following older pending-run instructions. Final raw data acquisition, verified backup and numerical/timing analysis remain pending; GitHub still has only the inspected 2338-job checkpoint. Preserve local raw files and use the documented no-automatic-publication backup procedure. These observations include 24/1/12-worker phases and must not be pooled as isolated-latency measurements.

**Paper C extrapolation/jerk-reference continuation (2026-11-05):**
Read [the new research handoff](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_RESEARCH_HANDOFF.md),
[exact fixed-S attribution](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_DECOMPOSITION.md),
[mu-policy catalog](paper/ngsim-jerk-case-study/notes/MU_POLICY_CATALOG.md),
[predeclared follow-up experiment](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_ABLATION_PLAN.md),
and [Biessy WH-extrapolation annotation](paper/ngsim-jerk-case-study/notes/papers/biessy_2026_extrapolation.md).
The user proposes that the specific d=3, nonzero-mu PLS trend
**plus a separate local-polynomial forecast** could be distinctive;
this remains an unverified **applied novelty hypothesis**, not a
claim of first PLS extrapolation (Biessy already extrapolated WH).
An exact algebraic 2x2 counterfactual separates the impact of mu
on the **historical fit** from its impact on the **cubic continuation**,
at the *same* smoothing parameter. The raw training mean of third
differences telescopes to boundary second differences; proposed
replacement mu policies are NOT implemented. This update contains
research notes, handoffs and **one deterministic algebra regression test**;
no Paper C empirical data, simulations, benchmarks, forecasts,
algorithm changes or manuscript changes.
Next agent: run a deterministic algebraic test and planned Paper C
experiment001 on a separate branch with reproducible output. Do not
merge or conflate with Springer Experiment011.


**Paper C literature notes (2026-11-05):** A source-grounded Markdown
literature review and annotations now live in
[paper/ngsim-jerk-case-study/notes/](paper/ngsim-jerk-case-study/notes/README.md),
with source inventory, individual paper notes, mathematical analysis,
manuscript outline and a future sequential experiment plan. The earlier
[NOVELTY_AUDIT.md](paper/ngsim-jerk-case-study/NOVELTY_AUDIT.md) is
preserved. The strongest close prior study is Fan et al. (2024);
Guerrero's nonzero-mean PLS formulation is established. A new essential
observation is that `mean(D3*y)` telescopes to endpoint second differences.
The six candidate BibTeX records have been staged in Paper C's references.
**No new simulations, NGSIM data downloads, results, figures or LaTeX
manuscript edits were performed.** The five-vehicle pilot and publication
ownership remain unchanged. Next: coauthor-approved literature incorporation,
a known-truth jerk simulation, and independent-vehicle evaluation.


**Parallel manuscript edit, 2026-11-04:** Draft [PR #112](https://github.com/heri-espino/trendestimation/pull/112) improves prose in the four primary papers and the direct-spectral-weights draft, corrects the CSDA B fixed-mean CV leverage diagonal and the CSDA A nonzero-mean polynomial endpoint, and adds a deterministic test plus [paper/EDITORIAL_LITERATURE_AUDIT.md](paper/EDITORIAL_LITERATURE_AUDIT.md). This is not a claim of exhaustive publisher-PDF verification. It does not produce Windows Experiment011 timing measurements, change scientific manuscript ownership or authorize submission/merge. Read the PR and source-to-claim ledger before revising any affected section.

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


The user has now explicitly approved the focused Experiment011 design, extended to d=4 and n=1024/2048/4096 (29 cases total). The earlier 252,000-cell Experiment008 full factorial remains archived provenance, NOT the authorized execution campaign. To preserve the prior validated design instead of multiplying ad-hoc scripts, `paper/benchmarks/experiment011/full_plan.py` invokes the Experiment008 manifest generator, validates all n=64/128/256/512/1024/16384/131072, d=1..6, mu=0/data/0.15, high/low amplitude, CV/GCV/BIC/AICc/MLE, ten complete pipelines, direct_s/mapped_lambda, and four workloads with M=100/1000/10000/100000 for grid workloads, deduplicating single-S cells. This is 252,000 PLANNED cells, not a 252,000-run result. The explicit 2GiB/compute-budget preflight marks infeasible operations. Real timing samples will be archived per independent block/repeat/host and paired to the naive baseline where feasible. No RMSE analysis. Caveat: current direct_s versus mapped_lambda is *on-demand versus cached S→lambda mapping of the SAME candidate set*, not two independent continuous minimizers.




## ACTIVE: Springer implementation article and Experiment011 (2026-11-03)

The user selected a **four-manuscript** structure:
(1) CSDA spectral numerical reliability at
`paper/csda-spectral-smoothness/`;
(2) CSDA theoretical computational costs at
`paper/csda-computational-costs/` (open PR #109);
(3) Springer *Computational Statistics*, measured
complete-criterion software implementation and runtime,
canonical `paper/main.tex` (main's old 36-page draft already
compiled);
(4) separate real FHWA NGSIM d=3/jerk application at
`paper/ngsim-jerk-case-study/`.
Also preserve the historical distinct SN Computer
Science `paper/computational-statistics-submission/` draft.

NEW branch `paper/springer-implementation-experiment011`
introduces `paper/PUBLICATION_MAP.md`,
`paper/AGENTS.md`, `paper/SPRINGER_AGENT_BRIEF.md`,
`paper/SPRINGER_READINESS.md`, and
`paper/SPRINGER_MANUSCRIPT_PLAN.md`.
Root/paper agent handoffs must route all future agents
there; do not duplicate CSDA B theory in Springer.

Experiment011 under `paper/benchmarks/experiment011/`:
29 predeclared case configurations in `cases.json`
(2 smoke, 15 pilot, 12 confirm), `campaign.py`
one-block runner (no implicit heavy run; confirm must
pass `--allow-confirm`), `verify.py` independent
status and parity validator, tests, source-controlled
plan, CI smoke workflow, Windows reproduction README,
and frozen `reference/experiment010_matched_n64_d1_bic.csv`
(48 real one-worker BIC rows, not new measurements).
It invokes `paper/benchmarks/experiment006/run.py`
from main instead of copying open Experiment010 research
branches (#100/101/103/104/105). Rotating method order
across 3 blocks supports a later paired pilot; an isolated
single worker measures latency, not 8-way task throughput.

CI hosted smoke run: https://github.com/heri-espino/trendestimation/actions/runs/41767817861
SUCCESS, 24/24 actual rows `ok`, 16 float64
paired comparisons, 0 reported parity issues.
Source SHA for that hosted run:
`c52291e77b6375c77e4aecfef55e2dd53362b0b7`.
The original 21-case plan declared 187 eligible and 5 budget
exceeded method/scenario cells (historical, not measurements or current
29-case counts). Generate the current checksum-versioned plan when needed.
Results, plan and environment committed to the
source branch by CI. **No Windows multi-criterion
pilot has yet been measured.** The Windows command and
result-branch workflow are in Experiment011 README.
Any numerical winner or confidence claim requires
independent multi-block Windows data and stronger
numerical checks where appropriate.

The existing Springer main-branch Experiment010
table mixes 8-worker SVD/naive with 1-worker CHOLMOD
archived runs; it must not be used for an
unconfounded solver rank. The independent matched
one-worker BIC source is
`results/experiment010-uncapped-PCAG103A-08-20261103T222938857Z-shard0-offset20`;
it has two repeats, one n/d/criterion setting only.
Current Springer's new study must compare full
CV and scalar GCV on matched candidate grids
and identical machine conditions, with all
resource skips and hybrid diagnostics accounted for.

DO NEXT: review preparation PR; run the two
smoke cases/targeted pilot on idle university Windows
VM (not whole factorial), store all raw output
on a new `results/experiment011-PCAG103A08-001`
branch, update `paper/SPRINGER_READINESS.md`,
independently audit, THEN write results-driven
Springer figures and revise `paper/main.tex`.
Do not merge without user authorization.

## Current Paper B revision — theory, exact CV and real implementation examples (2026-11-03)

PR #109 on branch `paper/csda-computational-theory` now includes
a compact exact-backend Table 2 and separate hybrid Table 3,
explicit SVD-versus-Cholesky regime guidance for scalar
GCV/AICc/BIC/ML versus exact CV, and four pinned
AwesomeFigures CAS-ready plots. Source script is
`paper/csda-computational-costs/render_theory_figures.py`.
Analytic work landscapes are illustrative arithmetic
units with assumed unit coefficients, **not measured
speed ranks**. Actual frozen one-worker/one-BLAS-thread
BIC timings come from 48 Experiment010 raw rows
copied verbatim to the paper's `data/` directory;
original archive timestamp 20261103T222938857Z
from source SHA f16f2bab6cfa37c6423c7f2d4554208efa9f683a.
No repeated large experiment.

The jerk illustration is from existing separate third
manuscript `paper/ngsim-jerk-case-study`, using real
FHWA NGSIM US-101 vehicle positions (CC BY-SA 3.0),
track 1 origin 185, 80 training positions, 20
chronological held-out positions, d=3, GCV S=.4 and
`mu='data'` measured only on training. The forecast is
an explicitly separate local polynomial continuation,
not intrinsic PLS or true jerk measurement.

The CSDA theory workflow installs pinned AwesomeFigures,
renders PDF/PGF/SVG from the exact CAS LaTeX template,
checks frozen numerical provenance, compiles the PDF and
archives all output and hashes on the PR branch. Before
editing read `paper/csda-computational-costs/THEORY_HANDOFF.md`.
Never merge PR #109 without authorization.


## Experiment005: sparse/iterative PLS, current branch

Branch: feature/experiment005-structured-solvers; PR #94.

Existing SVD/eigh/banded-Cholesky preserved; added banded_lu, sparse_lu
(SuperLU), optional sparse_cholesky (real CHOLMOD), and matrix-free PCG
with fft/dst/jacobi/none preconditioners. The new methods are fit-only.
Matrix A and RHS are built without a high-degree polynomial subtraction.

Review src/trendestimation/_structured_solvers.py, the integration in
src/trendestimation/solvers.py, tests/test_experiment005_structured_solvers.py
and paper/benchmarks/experiment005/run.py. Numerical correctness/parity,
normal-equation residuals, finite lambda, zero & infinity limits,
fixed/plug-in mu, convergence failures and factor-cache reuse are tested.

Do NOT claim fastest sparse Cholesky without separately installing and
timing optional SuiteSparse CHOLMOD. FFT/DST are approximate surrogate
preconditioners; convergence depends on conditioning and boundaries.

The next research step is to run the larger experiment005 preset on the
author's Windows workstation and publish the evidence to the repository,
then compare fit-only performance and full criterion selection separately.

Previous experimental timing data and the two CSDA manuscripts remain
unchanged. Maintain their provenance and do not alter recorded values.


## Experiment006: complete-criterion computational factorial — current research PR #95

The next sequential experiment lives under paper/benchmarks/experiment006/.
Draft branch: research/experiment006-full-computational-factorial; do not
merge while it is under numerical review. Existing Experiments001–005,
manuscripts, notebooks and results remain unchanged.

Core new mathematical algorithm: selected_inverse.py implements exact
banded-Cholesky Takahashi-style selected inversion O(n d^2), giving trace,
conditional EDF, exact fixed-mu LOOCV leverage and S(lambda) inversion
without dense eigendecomposition for d=1,...,6. Independent parity tests
validate across dense inverse and the public spectral scores.

run.py is the first integrated **three-method** full-criterion benchmark:
actual naive dense inverse, full SVD, and banded Cholesky plus selected
inverse. It times one/grid S x one/multiple independent series, and
direct-S versus S-to-lambda pretranslation. Seven n values up to 131072,
fixed mu=0/0.15, two observation amplitude scales and five criteria
are represented. The full n*d*mu*scale*grid*method*criterion tensor is
a *planned* factorial; only small test observations have been performed
by CI, not publication-scale Windows runs. plan.py records explicit
skips and missing complete-criterion implementations for the other
Experiment005 sparse/PCG fit-only methods.

The experiment must NEVER report that PCG fitting time is equivalent
to complete GCV/CV/MLE time. S=1 is lambda infinity (analytical
constrained limit); mu=data is conditional MLE only; RSS-BIC is
degenerate at S->0. Large nonzero-mu high-d polynomials need much
stronger numerical validation. Naive dense inverse is infeasible
for n=131072 (one 128-GiB float64 matrix).

Refer to paper/benchmarks/experiment006/README.md for PowerShell
worktree, factor levels, CLI and source retention. The user prefers
their workstation for heavy experiments and will commit/push raw
measurements on a separate branch. Do not automatically schedule
the full factorial on GitHub runners.

The next tasks are complete sparse/PCG statistical-criterion pathways,
a compiled selected-inverse kernel and adaptive high-precision S-grid
mapping, statistically fair paired CPU timings and analysis of
measured scaling versus theory. This is a draft research PR, not a
claim of final computational superiority.

## Experiment006 hybrid criterion extension (latest)

The experiment006 runner now includes six *explicitly named* complete
hybrid pipelines: banded_lu_banded_trace, sparse_lu_banded_trace,
sparse_cholesky_banded_trace, pcg_fft_banded_trace,
pcg_dst_banded_trace and pcg_jacobi_banded_trace. They add real
sparse/iterative fits PLUS an exact banded selected-inverse trace/
leverage/determinant diagnostic, with both components counted.
No hybrid is advertised as an intrinsic sparse-only exact CV implementation.
Pure Experiment005 methods still lack standalone criterion diagnostics.

The grid reuse cache is gated by estimated resident memory rather than an
arbitrary 1000-point limit; CHOLMOD remains optional and unavailable cases
are explicitly recorded. New parity tests test the resulting complete
criteria against independent SVD for d=1,2,3,6. The PR is draft #95.
The corrected Windows benchmark and complete timing tensor have NOT run.

## Experiment006 Windows runner operational handoff — 2026-11-02

The university Windows PC `PCAG103A-08` is NON-ADMIN. Its Conda installation
is `C:\Users\175199\AppData\Local\miniconda3`, and the **required**
environment is `trendestimation`, not the separate `trend-estimation`.
Do not use `actions/setup-python`, `pip install`, or `conda create`
on this machine. Use the already-tested workflow
`.github/workflows/experiment006-selfhosted-pilot.yml` with
`conda run --no-capture-output -n trendestimation python ...`,
Windows PowerShell (`shell: powershell`) and repository `src` on PYTHONPATH.

Failed attempts #41430441159 (missing pwsh) and #41430529868
(setup-python provisioning) did NOT measure solver performance.
The corrected workflow succeeded:
https://github.com/heri-espino/trendestimation/actions/runs/41437886131
No Python or package installation occurred. Existing numerical tests passed.

**Actual permanent results** are in
`results/experiment006-selfhosted-41437886131`, not only in ephemeral
runner output; additionally GitHub artifact ID 13136414474 captures
the raw files. The measured experiment source was commit
`05edb60c5e9540eecd0a9222dd144a6d1fbd703a`.

Pilot001: n=64, d=2, mu=0, low-amplitude GCV, grid M=100,
R=2 and 2 repetitions. 64/64 rows succeeded (4 backends).
Pilot002: n=128, d=6, mu=.15, high-amplitude ordinary CV,
grid M=100, R=2 and 2 repetitions. Only 40/64 rows succeeded:
24 rows marked `numerical_failed` (eight each for
banded_cholesky, sparse_lu_banded_trace and pcg_fft_banded_trace).
The high-order full-grid failures arise from KKT backward-error
checks near 1.18e-7–1.30e-7 for banded/sparse and PCG
relative-residual checks ~6.1e-9–8.9e-9. The full spectral SVD
returned 16/16 valid rows for this limited pilot.

The GitHub Actions job concluded successfully because it retained
and reported invalid numerical cells; this is **not** scientific
certification of all backends. Never count a partial high-order grid
as an acceptable timing winner. Before a larger timing factorial,
validate all d=6/high-S methods against the high-precision reference,
then decide numerical residual tolerances and which algorithms to
exclude or improve. Do not silently relax tolerances.

The first two-repetition pilot is insufficient to establish any
general fastest-method ranking or amortization exponent. Continue
only with bounded research slices and versioned results branches;
never merge other agents' work.

## Experiment006 verified high-order accuracy and guarded fallback (2026-11-02)

Numerical audit (non-admin Conda PCAG103A-08, Python stdlib Decimal,
85 digits, separate 55-digit convergence check):
https://github.com/heri-espino/trendestimation/actions/runs/41439239921
Permanent branch: results/experiment006-highd-41439239921.

28 cases/backend: n=128, d=5/6, mu=.15, 2 frozen seeds,
S=.75,.85,.90,.91,.95,.99,1. Shift-free SVD accurate 28/28
(relative forward error <=6.18e-9); primal banded Cholesky 16/28
(12 inaccurate, worst error 21.24); sparse SuperLU 22/28
(6 inaccurate, worst 6.86e-2); FFT PCG 14/28 accepted
(14 rejected by strict independent convergence check). No claim
that a small KKT residual guarantees forward accuracy.

The new explicit guarded_svd_cholesky policy selects actual full
shift-free SVD for d>=5 and banded Cholesky for d<=4, correctly
accounting for spectral setup/time. It is subject to dense
memory/runtime gates; it does NOT solve high-d at n=131072.
Tests/test_experiment006_highd_guard.py cross-checks independent
85-digit reference. Successful guarded runner pilot:
https://github.com/heri-espino/trendestimation/actions/runs/41439589986
results/experiment006-selfhosted-41439589986;
first slice 80/80 valid and second high-d slice 56/80
(16 new guarded rows all valid, 24 preexisting failures retained).

The original 24 failures remain scientifically relevant and
must not become falsely successful via looser tolerances. A robust
large-n high-d/very-high-S structured algorithm is still open.
The new evidence supports merging tested research scaffolding
as a *working experiment*, not asserting a universal computational
winner or completed full factorial.

## CSDA computational four-workload manuscript branch — 2026-11-02

Branch: paper/csda-four-workload-20261102; complementary to merged Experiment006 implementation PR #95 and its archived self-hosted runs. The user authorized merging the associated research PRs. Existing baseline paper,
its six AwesomeFigures vector figure families, archived 80,640-row
Windows timing results, and prior numerical companion are preserved.

The existing paper/csda-computational-costs/main.tex now includes:
- sections/structured_criteria.tex: exact banded selected inverse,
  conditional CV/GCV/BIC/AICc/ML computations, nonzero-mu RHS,
  nine honest end-to-end complete criterion pipelines.
- sections/experiment006_design.tex: four M×R workload configurations,
  n to 131072, d=1,...,6, fixed mu zero/nonzero, high/low magnitude,
  100/1000/10000/100000 S grids including exact S=1,
  matched direct-S/onetime-pretranslated-lambda policies.
- sections/experiment006_status.tex: historical measured evidence
  explicitly separated from the unrun large factorial and
  hypothesis testing protocol.
- BibTeX adds Erisman/Tinney (1975), selected inverse prior art.

The main.tex abstract reports only confirmed historical d=2/d=3
n=48 grid-reuse times; no new full-factorial results are claimed.
New paper CI: .github/workflows/csda-four-workloads-paper.yml.
GitHub-hosted LaTeX build copies original CAS class and references
pre-existing TeX-native AwesomeFigures assets without rerunning figures.
Outputs: main.pdf, publication hashes, archived GitHub Actions ZIP.

To extend results, retrieve real raw CSV and numerical status from
the Experiment006 results-only branch after a successful runner run.
Keep machine-specific timings and conditional performance conclusions
explicit. Confirm author order, coauthor consent, and citation metadata
before submission. The full factorial is NOT completed.


## Experiment007 — empirically locate backend switching surfaces for mu='data'

Research PR #97 (branch research/experiment007-data-mu-backend-frontier).
User correctly questioned the previous d-only guarded rule. No
production automatic backend selection is changed. Review
paper/benchmarks/experiment007/README.md and source under that folder.

The *primary* practical reference mean is mu='data',
mu_hat=mean(np.diff(y,n=d)), computed separately for every observed
series. Fixed mu=0 is retained ONLY as a controlled comparison;
no fixed arbitrary mu=.15 is used in this new experiment.
The mean of differences of known synthetic latent tau_true is an
oracle diagnostic, never passed to any solver.
A jointly optimized mu=mean(D tau_hat) is a DIFFERENT centered
penalty and requires independent theory and smoothness normalization.

The first successful Windows pilot on PCAG103A-08 (existing Conda
trendestimation, no installations) was:
https://github.com/heri-espino/trendestimation/actions/runs/41510249404
Results on branch results/experiment007-selfhosted-41510249404.
It produced 2304 fit-only timing rows and 12096 per-fit QA rows.
A script joined every method/time block to all required S and series
accuracy results; 1893/2304 timing rows were eligible for
PROVISIONAL descriptive comparison. Only 512 of 12096 QA records
used an independent 85-digit decimal reference, for selected
n<=128, high-d, high-S cells; remaining SVD proxy matches are
not certified forward accuracy.

First provisional mu='data' 7-S/3-series winners varied with n,
d and amplitude, contradicting any justified d-only switch:
d1-2 Cholesky across n=64/128/256; d3 switches among Cholesky,
SVD and sparse LU by n and scale; d4 among SVD, sparse LU and PCG;
d5-6 SVD often wins by being the only complete accurate method.
This is TWO-SEED exploratory evidence; e.g. a 1–3% PCG speed
advantage at n=256,d=4 is not a justified production choice.

The current runner workflow also has a 12-seed, three-repeat,
counterbalanced-method-order confirmation preset, with each
new run in its own results-only branch. Do not merge or set an
automatic default until this evidence and full criterion
requirements are reviewed. The five standard fixed-mu statistical
criterion formulae are not automatically the correct data-refitted
criteria for mu='data'.


## Experiment008: full-criterion computational timing tensor

Research PR #98, branch research/experiment008-full-factorial-timing.
The user explicitly wants all requested times (no RMSE), repeating
on PCAG103A-08 and preserving raw observations in GitHub. All
Cartesian cells are enumerated with resource eligibility in
paper/benchmarks/experiment008/run_batches.py, saved as a compressed
long-form full_factorial_plan.csv.gz. Actual measured times are written
only to per-slice raw_times.csv and their summary and paired naive
speedups; don't mistake planned/skipped rows for observed timings.

Actions run #41526378012 launched pilot and broad bounded batches;
large-n action #41527345441 covers n=16384/131072, d=1/6
with resource gates. The existing university runner uses
C:\Users\175199\AppData\Local\miniconda3\envs\trendestimation,
nonadmin, PowerShell 5.1 and no dependency installations.

All four workloads, exact S=1, full CV/GCV/BIC/AICc/MLE and
direct-S versus mapped-lambda coordinate policies are retained.
Actual mu='data' is each observed series' mean d-th difference.
For the fixed-mu criteria, opt-in conditional data-derived mean
is a CONDITIONAL PLUG-IN score, NOT a fully refitted-mean CV.
A fixed nonzero mu=.15 is retained solely as a controlled
reference case. The naive explicit-inverse method is baseline
only where feasible. Record every resource skip, fail and actual
measurement, and archive each workflow run under results/experiment008-*.
The entire 100000-grid x n131072 naive-inversion experiment is
physically infeasible and must not be falsely represented as completed.


## Experiment008 measured data (completed-hosted batches)

The full factorial design is **252000 planned cells**, but only
actual raw CSV rows with status=ok are timing observations.
Completed and archived measurements as of this handoff:

- results/experiment008-hosted-41528426191: 392 valid rows;
  initial CLI forwarding bug excluded other mu=data attempts.
- results/experiment008-hosted-41529170696: 632 valid rows,
  mu=data conditional flag correctly forwarded, no execution errors.
- results/experiment008-hosted-broad-41529218986: 2214 valid rows
  across 42 completed n,d slices, 8 timeouts, 2374 unrun slices.
- results/experiment008-naive-41530425009: 1008 valid rows;
  168 explicit-inverse GRID observations, all 5 criteria, mu0/data.

4246 actual valid timing records in 4 independent hosted batches
with different VMs; DO NOT pool hardware timing scales blindly.
See notes/experiment008_measured_computational_times.md for
sample measured means and theory caveats, source links and
exact counts. Run-level dataset includes environment.json,
paired_speedups.csv, batch manifest and full planned tensor status.

The Windows large-series and Windows bounded batch runs were also
launched. Only count them after Github pushes their raw data to
results/experiment008-* branches; do not invent large-n performance.
The original unbounded process was canceled; a corrected per-slice
45-second timeout and explicit slice statuses were implemented.

Research PR #98 has complete source + tests; no production solver
auto-selection default change, no RMSE optimization.


## Experiment009 SVD vs banded Cholesky theory and empirical surfaces

Open PR #99 on research/experiment009-cost-crossover-surface.
Read paper/benchmarks/experiment009/README.md and source
crossover.py before modifying. Frozen Windows data:
data/experiment007_fit_pair.csv (12-seed fits; n64/128/256,
d1-6, mu=data/0, M1/7 and R1/3) and
data/experiment008_aicc_data_n{64,128,256,512}.csv
(complete AICc selection, mu=data, high amplitude, mapped
lambda, M1/100 and R1/2). Both are from immutable results
branches, provenance paths preserved per record.

First completed run:
https://github.com/heri-espino/trendestimation/actions/runs/41537222327.
Updated analytic M* and class-balance run:
https://github.com/heri-espino/trendestimation/actions/runs/41537747991.
Committed figures/CSV/calibration JSON on
results/experiment009-crossover-41537747991.
Fit-only NNLS trained n64/128, holds out n256:
61/61 of comparable predictions correct, but all 61 true
winners are Cholesky. AICc trained n64/128/256,
holds out n512: 8/8 correct, BUT all 8 winners
Cholesky (M1 only), and SVD M100 grid n512 was
not eligible. Thus NO successful empirical boundary
validation; training classification 137/142 fit,
46/60 AICc. Do NOT quote 100% holdout as evidence
of universal crossover. The model extrapolates M/n and
is constrained by poor numerical high-d Cholesky cases.
README and notes/experiment009_crossover_findings.md
give actual comparison tables and next experiments.

The derived theoretical conditional break-even grid size is
M*=(a n^3+b R n^2)/(u n d^2+v R n d-c_C R n^q),
when denominator positive and factors shared. q=1
for global scalar scores and q=2 for CV/leverage or
full fitted trend. Fit-only Cholesky WITHOUT reuse has
MR n d^2 factor cost; use the distinct equation.
Empirical calibration found some coefficients zero due
to underidentification—do not misread this as eliminating
the corresponding asymptotic theoretical work.

Proposed output: provide theoretical and empirical
multi-parameter surfaces with separate numerical
reliability/memory masks; no production switch yet.


### Springer paper final empirical table and compilation (2026-11-03)

The user asked for final main paper/main.tex, real empirical tables,
paper PR merge and GitHub Actions PDF compilation. The dedicated
paper/computational-statistics-final-evidence branch adds
paper/sections/experiment010_three_backend.tex and 48 genuine timing
rows copied from immutable results branches:
results/experiment010-uncapped-PCAG103A-08-20261103T165925192Z-shard0-offset20
(SVD and naive) and
results/experiment010-uncapped-PCAG103A-08-20261103T193236486Z-shard0-offset26
(sparse CHOLMOD). All three have 16 valid rows. Compared with SVD,
maximum relative selected-BIC score differences were 2.321e-12
for naive and 4.463e-13 for CHOLMOD. Numerical times are
DESCRIPTIVE because source parallel worker counts differ (8 vs 1).
The check_table.py script validates source metadata and all recorded
medians. The computational-statistics-paper.yml workflow rebuilds the
Springer PDF and uploads artifacts; on the dedicated paper branch it
also commits the PDF and submission ZIP. Do not automatically merge
the separate nested Experiment010 research stack with this paper PR.

### CHOLMOD 0.5 code fix for main (2026-11-03)

Standalone fix/scikit-sparse-v05-main cherry-picks only the library
CSC-array CHOLMOD 0.5 adapter and the two mocked compatibility tests
from the already verified Experiment010 research PR #106. User's real
Windows CHOLMOD fit agreed with banded Cholesky to maximum error
1.2948756650255078e-13, and 110 targeted tests passed. The mainline
source fix remains independent from the nested Experiment010 runner
PR stack and from the Springer paper manuscript PR. Full handoff is in
notes/scikit_sparse_v05_windows.md.


### Paper B scope decision and new archived three-method run (2026-11-03)

The user chose to focus on a theoretical Paper B at
paper/csda-computational-costs/, with a distinct future Springer
implementation/real-runtime article. Branch
paper/csda-computational-theory introduces the formal full-criterion
T_A(n,d,M,R,C;epsilon,theta) model, exact banded Gaussian
likelihood identity, spectral and selected-inverse cost proofs,
d=1 cosine spectrum, conditional crossover proposition, and
a small deterministic regression checker. The new CSDA main.tex
omits the existing empirical timing/result/experimental-plan
sections (preserved unchanged in Git), and the new CSDA theory
GitHub workflow compiles exact Elsevier CAS without benchmarks.
Consult paper/csda-computational-costs/THEORY_HANDOFF.md.

A new matched serial Experiment010 three-method run was completed
and pushed to results/experiment010-uncapped-PCAG103A-08-20261103T222938857Z-shard0-offset20,
source f16f2bab6cfa37c6423c7f2d4554208efa9f683a. It has
three completed methods (SVD, naive, sparse-Cholesky+banded
diagnostics), one worker, one BLAS thread, n64/d1/BIC
mu=mean(Dy), 100000 candidate grid, 2 repeats, 48 valid
timing rows and matched score-parity records. Keep this
experimental archive unchanged, label as a single-case
runtime check only, and reuse it for the Springer methods paper.

## Historical Experiment010 runner handoff (not the active Experiment011 schedule)

## Experiment010 proposed cross-backend research after merged #98/#99

As explicitly requested by the user, PR #98 and PR #99 have been merged
into main. New design-only research branch:
research/experiment010-multibackend-frontier-design.
Primary protocol: paper/benchmarks/experiment010/README.md.

Scientific objective: predict and empirically validate the fastest
*complete* PLS criterion pipeline for each n,d,M,R,criterion,mu-policy,
S-grid,cache/hardware regime, while excluding numerically inaccurate,
unavailable and memory-infeasible candidates. Cross mu=0 versus
mu='data'=mean(D_d y) per series versus fixed mu=c (starting with
c=0.15), keeping conditional plug-in CV/GCV/AICc/BIC/MLE semantics
honest. Include all existing ten Experiment006/008 method names rather
than only SVD/Cholesky; guarded is a derived policy, hybrids charge their
banded diagnostics, CHOLMOD is never silently substituted. Compare
native S selection with a *single pretranslated lambda grid of exactly
those S candidates*, shared across criteria/series where appropriate.
S=1 is an exact infinite-penalty constrained fit. Include translation
cost and cache memory; no blanket claim that pretranslation always wins.

The new empirical claim to test is a calibrated *theoretical* minimum
among independently numerically certified and computationally feasible
methods, plus fallback to the next candidate on unexpected resource or
accuracy failure. Cost models, one-class boundary holdout limitations,
paired measured regret versus an observed oracle, and invalid/missing
statuses must be documented. No new numerical runs, production selector,
or manuscript timing claims were performed in this protocol branch.

Follow repository-first experiment-numbering and archive every result
with source/environment provenance. University PCAG103A-08 uses the
existing non-admin Conda environment trendestimation; no reinstall.


### Experiment010 runnable all-method work and first Windows execution (2026-11-03)

PR #100 now contains paper/benchmarks/experiment010/run_batches.py,
tests/test_experiment010_runner.py, the full-factorial manifest and
bounded checkpointed experimental batches. Existing Experiment006 exposes
an optional --seed CLI for deterministic paired repetitions.
The university Windows workflow was launched on the user's own
PCAG103A-08 and passed local numerical prerequisites:
https://github.com/heri-espino/trendestimation/actions/runs/41586066141
Its smoke/pilot jobs archive raw timing CSVs, machine environment, exact
failure statuses, and score-parity outputs on immutable per-run branches.
DO NOT claim a finished 50,400-case execution until actual outputs prove
it; run the remaining shards with --start-attempt cursors. A score-parity
check is NOT a high-precision numerical forward-error certificate.

The general PR CI initially failed only for a lint-unused import in
tests/test_experiment010_runner.py; fixed in the next commit. The
Windows workflow push trigger is deliberately gated to an explicit
REQUEST_RUN.md path to prevent any subsequent code/doc fix from
restarting costly university-VM measurements. The existing active
run is unaffected. To rerun the workload later, explicitly update
that request file or use a supported workflow_dispatch after merging.
No new numerical dispatcher or all-backend timing conclusion is yet
verified, and this draft PR must not be merged without approval.


### Experiment010 first measured outcomes, bug diagnosis and remediation

Actions #41586066141 completed both jobs successfully on PCAG103A-08.
Source SHA fc76c8c9d5366870e665b0897137da71e00f0dd7.
Smoke result branch results/experiment010-41586066141-a1-smoke:
30 completed method-cases, 420 valid timing rows, 420 spectral selected-score
parity successes (no independent high-precision forward certificate).
Pilot branch results/experiment010-41586066141-a1-pilot:
60 of 1800 planned method-case attempts (next_attempt_offset=60),
720 valid raw timing rows, 616 score parity, 104 disagreements, 180 partial.
All ten method *policies* attempted; CHOLMOD optional backend not installed.
The run is NOT the complete 50,400-case factorial.

Diagnosis: 100 discrepancies at n64,d5,mu=data,MLE largely reflect a
normalization omission in the finite-lambda banded/hybrid/naive MLE
benchmarks; exactly logdet(D D.T)=66.32448169 for n64,d5 was omitted,
while spectral MLE and S=1 use the normalized score. We fixed the
experimental scoring functions using an analytic log-gamma determinant
formula in paper/benchmarks/experiment006/selected_inverse.py and the
naive benchmark, with new tests/test_experiment010_mle_normalization.py.
4 discrepancies at n64,d6,mu=0.15,CV remain for independent numerical
analysis. Raw original results are permanently preserved and NOT
retroactively repaired. A fresh corrected run is required and must
be archived independently. See
notes/experiment010_mle_normalization_audit.md and
paper/benchmarks/experiment010/RESULTS_INDEX.md.


### Experiment010 corrected rerun and extended pilot (2026-11-03)

The MLE normalization fix was validated in GitHub Actions
#41587467639 (smoke and pilot both successful; all 4 CI checks pass).
Corrected raw archives are on
results/experiment010-41587467639-a1-smoke and
results/experiment010-41587467639-a1-pilot.
Corrected pilot: 60 method-case executions, 720 actual valid timing
rows, 704 spectral selected-score parity-only matches, 16 mismatches
(ALL naive inverse: 12 n64d5 mu=data MLE, 4 n64d6 mu=0.15 CV),
180 invalid/partial rows. Old pilot #41586066141 had 104 mismatches;
do not pool old unnormalized and new corrected MLE score values.
In progress: continuation run #41587723422 with bounded
offset windows 60,120,180,240 and immutable result branches.
Refer to paper/benchmarks/experiment010/RESULTS_INDEX.md.


### Experiment010 pilot through cursor300 and targeted n256/n512

All four windows of Actions #41587723422 passed on the
university Windows VM; offsets 60,120,180,240 each
finished 60 method-case attempts with valid rows
680,840,840,840 (total 3,200). All 3,200
selected-score parity-only audits passed; remaining
recorded statuses were invalid/partial. Together with
corrected first pilot, 300 of 1,800 pilot method-case
attempts have been run and 3,920 successful timing
records preserved. Corrected smoke adds 420 records.
Result branches are
results/experiment010-41587723422-a1-pilot-offset60,
...offset120, ...offset180, ...offset240.
All full runs are immutable and traceable via source SHA.

The next targeted balanced n256/n512 run is
Actions #41642508020 with two nonoverlapping
frontier offsets0/60, 120 scheduled method-case
attempts. Examine results/experiment010-*frontier*
before making numerical conclusions. All 3 mu
policies crossed for (n,d,criterion) blocks
(256,1,GCV),(256,5,MLE),(512,2,AICc),(512,6,CV).
This is not a 50,400-combination exhaustive sweep.
Independent high-precision forward certification,
calibrated cost-model regression, and held-out oracle
regret are still future work; never silently
conflate criterion parity with numerical validity.


### Actual n256 higher-n empirical evidence

Actions #41642508020 first offset0 finished successfully,
archive results/experiment010-41642508020-a1-frontier-offset0.
60 complete method-case attempts, 666 valid raw timing
rows, 664 criterion parity-only matches, 2 disagreements
(naive inverse n256d5 mu=data MLE), 222 failed/partial.
Three-reference-mean paired n256d1 GCV comparisons:
one S cold banded Cholesky approximately 8ms vs
SVD 13ms, but M100 grid Cholesky approximately
60ms vs SVD approximately 25ms; consistent
workload-specific crossover for all mu=0/data/0.15.
Two repeats only. n256d5 MLE: Cholesky single-S
recorded status ok but 100-S did not have valid full
repeats; SVD/guard did. Numerical accuracy must be
independently validated before calling a fast solver
admissible, especially at d5. The n512 second block
offset60 is independently archived and must be read
before any claims. See RESULTS_INDEX.md.


### Experiment010 full grid continuation (2026-11-03)

The independent research/experiment010-comprehensive-grid branch
implements full plan-only output and safe sharded actual runs.
The immutable complete plan at
results/experiment010-41647428485-a1-comprehensive-plan
contains 5040 cases, 50400 method-case attempts and
403200 method/workload/coordinate planning records:
264240 conservatively eligible, 106320 work-budget-exceeded,
26880 dense-memory-infeasible, 5760 naive-runtime-infeasible.
These are not measured timings. The first actual measurement
workflow is https://github.com/heri-espino/trendestimation/actions/runs/41647428485;
check each shard's results branch before claiming success.
Two repeated timings, R=2 for multiple-series mode, fixed
80M work-unit cap, 2 GiB dense-memory cap and 25-second
per-method timeout. Continuation offset comes ONLY from
a prior batch_summary.json for the same shard index/count.
See paper/benchmarks/experiment010/COMPREHENSIVE_GRID.md.
Paper scope limited to independent numerical correctness,
actual all-ten-method end-to-end timing and failure rates.
No added cost-oracle/fallback policy research per user direction.


### Experiment010 uncapped local rerun / source handoff

User rejected the 25-second artificially censored timings and
requested uncapped execution manually on university Windows VM.
See paper/benchmarks/experiment010/UNCAPPED_LOCAL.md, source
research/experiment010-uncapped-checkpointed and draft PR #103.
Optional `--no-time-limit` in Experiment010 removes outer method
and batch wall-clock thresholds and sets estimated max_work=inf.
Experiment006 `--allow-unbounded-runtime` permits physically
feasible methods to run without guessed n-only runtime exclusions.
The original experiment result branches and PR #101 are preserved.
Physical dense RAM guard remains. Experiment006 saves atomic
raw_times.csv after each completed row, outer controller streams
method stdout/stderr to logs, PowerShell launcher archives each
batch on a unique `results/experiment010-uncapped-*` Git branch
and prints cursor. No uncapped measurement has been verified or
claimed merely because the source was published; the user will
run it on PCAG103A-08 and can supply the GitHub result branch.


### Experiment010 parallel local VM revision — 2026-11-03

The user showed actual sequential n64 d1 AICc high M=100000
subprocess durations: naive_inverse 139.45s, spectral_svd 88.31s,
banded_cholesky 220.56s, guarded_svd_cholesky 220.67s,
banded_lu_banded_trace 244.08s. These are self-reported VM
subprocess durations, **not** numerical accuracy certification.
The user requested acceleration with 32 logical processors.
Branch research/experiment010-parallel-local, draft PR #104
stacked on #103, implements 8-worker process-level parallelism
(one BLAS thread per process) with adjustable count up to 32,
explicit aggregate dense-memory reservation, disjoint raw result
paths, streaming errors and checkpointed central ledger. Read
paper/benchmarks/experiment010/PARALLEL_LOCAL.md for exact
safe PowerShell commands; do not overlap the still-running
serial shard0 offset10 attempt IDs. No parallel run should be
claimed completed without its actual GitHub results branch.
Parallel timing is throughput under load, not comparable to
isolation-based timing without a controlled comparison.


### Windows WinError 5: preserved uncapped offset10 results / fix

The user's VM sequential uncapped batch of 10 method-case attempts
on shard0 starting at offset10 finished all ten subprocesses, but
`archive_ledger()` failed on the final `Path.replace` with
Windows `PermissionError: [WinError 5]`. The launcher archived
all the raw results, `method_attempts.csv`,
`method_attempts.tmp`, environment, logs, and outcomes.json:
results/experiment010-uncapped-PCAG103A-08-20261103T155726693Z-shard0-offset10.
Both ledgers contain 10 completed_with_csv subprocess statuses;
9 have 16 valid timing rows each; sparse Cholesky has 0.
No batch_summary.json exists because of the final checkpoint
exception; next shard0 cursor is nevertheless **20**, not 10.
The correction in PR #104 adds Windows atomic-replace retries,
preserves an explicit versioned fallback CSV, and tests both
transient and persistent locks. Parallel summary points to the
actual checkpoint file. Do not confuse operating-system access
errors with numerical failure, do not re-execute archived attempts,
and do not infer high-precision accuracy from status=ok.


### Experiment010 focused large three-method decision (2026-11-03)

Following the successful parallel uncapped batch on
results/experiment010-uncapped-PCAG103A-08-20261103T165925192Z-shard0-offset20
(n64,d1,mu=data, high amplitude,BIC,M100000; 8 workers,
1109.304s; 144 valid selected-score parity rows, 8
`setup_failed_ImportError` CHOLMOD rows), the user explicitly
chose to keep *only* naive_inverse, spectral_svd and
sparse_cholesky_banded_trace for the larger grid.
New independent research/experiment010-focused-three branch
implements explicit selected methods while preserving all original
10 method slots in the shard cursor, and marks the seven omitted
methods as `method_not_selected` in the ledger/manifest.
Sksparse/CHOLMOD is missing on the user's Windows Conda VM;
new code tests the optional import once and records
`dependency_unavailable` rather than repeatedly launching
failed processes. This leaves two operational selected solvers
unless the dependency is installed; do not claim a valid three-way
numerical comparison. Dense memory gates remain. Shard0 cursor
now **30** for future work. Read
paper/benchmarks/experiment010/FOCUSED_THREE.md and do not
merge active research PRs without approval.


### Experiment010 optional scikit-sparse 0.5 API migration

The user's Conda Windows VM now imports `sksparse.cholmod`,
but the old verification call `cholesky(A)(b)` failed with a
`tuple object is not callable` exception: scikit-sparse 0.5
changed to `cho_factor(A).solve(b)` and CSC sparse arrays.
Branch `research/experiment010-cholmod-v05-compat` introduces
explicit `csc_array` conversion in the new CHOLMOD adapter,
keeps 0.4 `cholesky(...).solve_A` compatibility and mock-based
regression tests. Experiment010 optional preflight now exercises
an actual small CHOLMOD PLS fit and compares to banded Cholesky
rather than treating an import as proof. Read FOCUSED_THREE.md
for commands. The user's real VM must pass the tests before a
new sparse-only backfill; prior results branches remain immutable.


### CHOLMOD verified on Windows VM — November 3, 2026

On the Windows Conda `trendestimation` environment, the user ran
`tests/test_experiment005_structured_solvers.py` and
`tests/test_experiment010_parallel.py`: **110 passed in 3.15s**.
They also compared the *real installed* `PreparedPLSSolver`
sparse-Cholesky fit versus banded Cholesky with
`n=64,d=2,lambda=2,mu=0.15,seed=42`: maximum absolute
difference **1.2948756650255078e-13**, `PASS: True`.
This verifies the sparse fitting backend for one case, not the
full criterion pipeline or accuracy over all n,d,lambda.
Seven GitHub CI checks on compatibility commit `ab3a427` also
passed. See `paper/benchmarks/experiment010/FOCUSED_THREE.md`
for reproducible commands and one-slot sparse-only backfill
(offset 26, shard0, count16, one method attempt). Do not overwrite
original n64 BIC result branch or redo nine successful methods.
The fate of the prior focused offset30 batch is unverified;
inspect and preserve VM-local outputs before assuming its
resume cursor.

## Historical empirical manuscript handoff (superseded by four-paper map)

## Evidence-bounded computational manuscript snapshot (3 November 2026)

Independent paper branch: paper/observed-computational-study,
based on the exact head of the still-open draft Experiment010 PR #100,
not merged into main. Existing paper location:
paper/csda-computational-costs/main.tex. Its newly completed
result section is sections/experiment010_observed.tex, and
full source/run ledger is OBSERVED_RESULTS_SNAPSHOT.md.

The manuscript uses **only actual archived corrected data**:
450 executed method-case attempts, 5570 status=ok timing rows,
5480 selected-score parity-only matches, 18 disagreeing records,
72 lacking spectral reference, and 1102 failed/partial observations.
All ten full-criterion policies appear; no synthetic times for
CHOLMOD unavailable, dense infeasible or incomplete methods.
Matched n256,d1,GCV,mu=0 one S: Cholesky 8.13ms, SVD 13.80ms;
matched 100 S: Cholesky 61.31ms, SVD 26.68ms. Three mu
policies zero/data/fixed 0.15 support this descriptive reversal.
Pre-correction MLE normalization discrepancy and its exact log
determinant correction are reported with both immutable source
versions. Separate high-precision Experiment006 reference is
never equated with criterion-score parity.

No validated ten-method dispatcher, cross-machine universal
winner, full factorial or untested n>=1024 timing is claimed.
Prior historical manuscript and figure records are preserved.
Build final PDF from author-supplied Elsevier CAS template
without re-running numerical experiments. Do not merge paper
branch or PR #100 without explicit authorization. Check
the CI/PDF outcome and inspect figures/text after compilation.


### Finished computational-paper index and PDF

Paper branch paper/observed-computational-study, review PR #102.
Published branch PDF: paper/csda-computational-costs/main.pdf
(Elsevier CAS, 15 pages; compiled by Actions run #41649687050,
whose original TeX source SHA and final PDF hash are committed).
LaTeX results: sections/experiment010_observed.tex.
Observed full-case and raw timing provenance:
OBSERVED_RESULTS_SNAPSHOT.md. Reproducible project chronology:
PROJECT_HISTORY.md (Experiments005–010 and earlier historical corpus).
Do not confuse the completed **bounded empirical paper** with
the uncompleted factorial or a numerically certified dispatch policy.
Both PR #100 and dependent paper PR #102 remain unmerged,
pending coauthor review and explicit authorization.
