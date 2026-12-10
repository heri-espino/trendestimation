**Banded partial-runtime publication revision completed (2026-12-10):** PCAG103A-08 (runner ID 21) workflow [#48673884822](https://github.com/heri-espino/trendestimation/actions/runs/48673884822) succeeded from source commit 157d276ffd8d3e635df2ab46e630891e57674b92. Immutable source-matched outputs are on results/csda-I-publication-n512-pc08-48673884822-a1 (archive commit 95e67766d0a8f3aa36fdb4b60b1c4bd36f1caea7). The main PDF is 16 pages, 615,824 bytes, SHA-256 5561B9562D2C106237ADAFFBD96F944D7ABA3E49409BBDF973346544E192564A; the 7-page Supplement is 180,306 bytes, SHA-256 806D800D8C7A4435DC579D6488681875CD3D4EB121EE1BB58EE716EE6D62FEB7. STIX fonts are embedded, no unresolved citations/references remain, and both hard column-margin checks pass. A pre-existing 123.627 pt overfull box at the main title block (maketitle, line 81) remains; no body paragraph exceeds the 0.5 pt threshold.

The publication range remains n=64,128,256,512. All Banded partial times are now retained with asterisks in the 40- and 1000-candidate timing tables and figures; the violin/box plot includes the 40-grid partial observations. The Supplement reports every failed run's elapsed time, failure index, completed candidate count and KKT backward error. Experiment007 replayed only the 12 publication-scope failed 40-grid Banded cases because Experiment005's original exception records did not retain elapsed time. These are instrumented replay times, not original Experiment005 wall times. Experiment006's 1000-grid elapsed-to-failure values are taken directly from its frozen raw records. No full experiment was rerun and no tolerance was changed.

40-grid median Banded partial times (ms): n=256 CV 57.36, GCV 41.62; n=512 CV 97.25, GCV 71.83. Corresponding first-score latencies (ms): 2.16, 1.81, 4.13, 3.39. The 40-grid KKT backward-error range is 1.318e-7 to 2.547e-7. Failures occur at candidate 40/40 for n=256 (39 completed) and 35/40 for n=512 (34 completed).

1000-grid median Banded partial times (ms): n=256 CV 1411.45, GCV 1044.35; n=512 CV 2447.09, GCV 1793.00. First-score latencies (ms): 2.21, 1.83, 4.24, 3.46. The KKT backward-error range is 1.009e-7 to 1.093e-7. Failures occur at candidates 984 or 986 for n=256 (983 or 985 completed) and candidate 857 for n=512 (856 completed). The unchanged KKT threshold is 1e-7.

The line-plot x axes now show only 64, 128, 256 and 512; asterisks appear on partial-search panels, not on first-score-only panels. The violin/box plot marks the partial Banded groups. The source branch PR #176 remains open and unmerged. Do not rerun Experiments005/006; Experiment007 is the targeted timing replay. Do not merge or submit without author authorization.

## CSDA Part I author-declaration and AI-method disclosure build (2026-12-09)

The end-matter uses the Elsevier headings for CRediT, Funding, Declaration of competing interest, Data availability, and the generative-AI declaration. Because historical project records document AI-assisted development of selected reproducibility notebooks, numerical benchmark scripts and tests, a corresponding disclosure was added to `sections/focused_spectral.tex` as well as the end-matter statement. The model versions for those historical coding interactions were not consistently retained and are identified as such.

PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13 pages, 502,987 bytes, PDF SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral/STIXMath are embedded and the hard column-margin check passed. The immutable PDF/log/font/PDF-info archive is `results/csda-I-right-only-pc08-48438932637-a1`. No experiments or figure renderers were run. Funding, CRediT roles and competing-interest content remain pending confirmation by both authors.

**CSDA Part I Experiment003 and final source-matched build (2026-12-09):** The seed-32 experiment uses polynomial degree p=0,...,5 and PLS difference order q=p+1, with 64 training observations and seven held-out points ending at x≈6.981 (display axis x=7). PCAG103A-08 run #48431175153 generated the actual-data AwesomeFigures dashboard (observations as dots and continuous degree-matched continuations) and passed eight numerical/output tests; experiment source SHA 349949bd8418a92f30760a3d6ebbf674ae831543, results archive results/csda-I-experiment003-pc08-48431175153-a1. The corrected abstract was compiled separately from frozen experiment outputs on PCAG103A-08 in run #48433185260: 13 pages, embedded STIXGeneral/STIXMath, PDF SHA-256 338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615, source SHA a772875ccd5a9353abad5fc1c1eb682d50067fdd, build archive results/csda-I-right-only-pc08-48433185260-a1. CV selects p=5 at s=1; p=3 has the lowest seven-step held-out signal RMSE 0.0596 in this single realization. Forecast errors remain evaluation-only. Experiment001/002 and the separate weighted Part II remain unchanged.

Part I PR #171 was merged into main as commit c51f268afee2f8813d37e6bfdad1c872f337d0fd. The final source, actual-data AwesomeFigures dashboard, experiment outputs, selection table, logs and 13-page PDF are in main. The final PR-head CI and compact manuscript build passed; the source-matched PC08 PDF is from Actions #48433185260 (SHA-256 338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615). Part II PR #169 remains separate and open; the advanced weighted manuscript is unchanged. Do not rerun Experiment003 or alter Part II without authorization.

**2026-12-09 CSDA Part I final build:** PR #170 contains the compact 13-page manuscript, compiled on PCAG103A-08 by Actions #48423311607; PDF SHA-256 196408832208f2e9038dd976ae24e8004d10d3ad9b37ba66d5834c70c024b646. Experiment002 #48423092653 passed seven tests, preserves Experiment001 and adds d=5 with 17-step extrapolation to x=8. The manuscript section consumes the generated selection table and vector figure. PR #170 was merged into main as f0af7be. Main CI passed after the merge (run #48424541984) and after the documentation follow-up commit (run #48424944162). Part I is complete and source-matched; leave Part II PR #169 open and do not modify the advanced weighted manuscript without explicit authorization.

**2026-11-20 Experiment013 small-run result and AICc fix:** Archived 100-seed small-phase evidence is on `results/experiment013-experiment013_small_20261120_152655_6460`, source 2bca40b8. All 6,000 observed numerical-failure statuses concentrate in AICc because the benchmark prematurely aborts on the scorer's +inf inadmissibility sentinel. A new source revision (separate PR) makes +inf a timed, recorded invalid candidate and continues criterion evaluation. Run a tiny `-Criteria aicc` pilot before AICc-only 100-seed remediation; retain original results and source version. Medium/large phases have not been measured or published, and neither has a Springer revised PDF.

**Springer complete d=1/2/3 grid (2026-11-19):** See [Experiment013](benchmarks/experiment013/README.md) for the requested seven n values, five selection criteria, naive/banded/SVD methods, 100 real seeds, four candidate counts and first-use amortization checkpoint. New `Run-Grid.ps1` provides dry-run, phased Windows 11 execution/resume and immutable branch push without altering any historical Experiment011/012 artifacts. Resource-unsafe cells remain explicit. No new numerical results or updated Springer PDF exist until VM execution and source-audited rendering.

**2026-11-19 Springer continuation:** New Experiment012 provides a bounded 100-seed single-worker complete CV/GCV amortization design across explicit inverse, banded Cholesky and spectral SVD. Experiment011 now has a non-overwriting three-seed extension script for s100–s102 (87 new jobs), but its original 97-seed data and manuscript remain unchanged. See `benchmarks/experiment012/README.md`, `benchmarks/experiment011/complete_100_seeds.py` and `SPRINGER_READINESS.md` for manual PC08 execution and validation rules.

**SVD-versus-eigendecomposition clarification (2026-11-16):** On a dedicated manuscript branch, Springer `paper/sections/experiment011_methods.tex` now explicitly distinguishes SVD of `D_d` from eigendecomposition of `Q_d=D_d^T D_d`: exact mathematical equivalence and shared amortization, with a numerical motivation for avoiding Gram formation but no claim of universally superior SVD timing or accuracy. The unified CSDA `sections/algorithms.tex` supplies a proposition and proof of the positive-spectrum conditioning identity, and `sections/stability.tex` supplies smoothness-inversion sensitivity. Deterministic unit tests are in `paper/csda-unified-theory/tests/test_svd_gram_equivalence.py`. Existing manuscripts, figures, experimental data and compiled PDFs otherwise remain unchanged; new PDFs need a source-matched LaTeX-only rebuild. Do not rerun Experiment011.

**Current three-paper mainline release, 2026-11-14:** [LATEST_PAPERS.md](LATEST_PAPERS.md) now indexes updated Springer, unified CSDA, and Paper C compiled manuscript PDFs. Latest source-backed Springer 19-page PDF and 33-page atlas from PC08 #43630631770; Paper C 14-page Elsevier draft and 12-page AwesomeFigures atlas from PC08 #43631207424. The Paper C experiments source/tests, workflow and scientific editorial notes were integrated without replacing newer Springer/CSDA handoffs. The divergent Paper C PR #132 remains an alternative, not a concurrently adopted final draft. No manuscript submitted.

**2026-11-14 AwesomeFigures manuscript visual atlas (publication-ready plot scope):** User requested extensive plots, AwesomeFigures styling, and repository integration. Added isolated `paper/experiment011-awesomefigures-gallery` PR #135 on top of manuscript PR #126. The source-only `visualization002` renderer generated 42 evidence-linked PDF/SVG/PNG figure sets (nine canonical Springer plots plus 33 supplementary figures in a 33-page gallery) using pinned AwesomeFigures 0.1.0 `latex_style` and actual Springer 372pt TeX typography. All nine figure typography sidecars report no warnings. Successful PC08 run #43630631770 passed 10 numerical/source-only tests, rebuilt the 19-page paper, and archived a PDF SHA-256 `3c9b1e7a8359e0970678fd8d9f271da4e05729d5b7876f69ba3c21426a258471`. Complete QA: [visualization002/FINAL_VERIFICATION.md](benchmarks/experiment011/pc08_empirical/visualization002/FINAL_VERIFICATION.md). The raw campaign is untouched and no experiments rerun. Visual PR #135 is authorized for merging into its existing manuscript base; do not merge PR #126 or handoff PR #124 to main without separate authorization.

**LATEST Springer KKT numerical-methodology revision (2026-11-10; supersedes older PDF links below):** The canonical Springer `paper/main.tex` in draft [PR #126](https://github.com/heri-espino/trendestimation/pull/126) now rigorously derives the unconstrained first-order optimality equation from PLS, explains source-actual banded factorization -> solve -> residual check -> selected inverse/criterion pipeline, compares the implementation's scaled optimality residual to conventional normwise linear-system backward error, justifies residual-based acceptance with verified references (Boyd--Vandenberghe 2004; Higham 2002; Golub--Van Loan 2013; Stellato et al. 2020), and keeps the 1e-7 tolerance explicitly implementation-specific. A new vector figure, from the unchanged frozen tensor, shows exactly 9096 rejected banded method-level rows (CV 3384, GCV 4160, MLE 1552; median 1.4078566e-7) without inventing accepted-residual values. Algebraic regression suite **10/10 passed**. The **NEW 19-page Springer PDF** was freshly compiled on the correct PC08 Windows runner in successful [Actions 42769877846](https://github.com/heri-espino/trendestimation/actions/runs/42769877846), source SHA `15349249c1f5bcf518a5e4fd0eabbdc9c79cb28e`, PDF SHA-256 `69e5dc84936e1c7a6db4690373cc982baa1e26d5afc614f8006dfa2525751c29`, 808912 bytes, archived under [artifacts/springer-empirical-pc08-42769877846](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42769877846). No TeX errors, unresolved references or overfull boxes; all 19 pages extracted/rendered and visually inspected. Exact source-backed figures/QA: [kkt001/FINAL_VERIFICATION.md](benchmarks/experiment011/pc08_empirical/kkt001/FINAL_VERIFICATION.md). No benchmark rerun, source tolerance change, raw data modification, merge, or journal submission. Draft PR #126 remains unmerged, stacked on #124; author declarations still require confirmation.

**CURRENT Springer manuscript (Nov 9, 2026; supersedes older PDF links):** The requested complete figure/table redesign has been integrated in canonical `paper/main.tex`: eight revised vector figures (stacked method-color reliability and cost allocations; matched violin/box/seed distributions; paired full-grid numerical completion; high-order failure mechanisms; single-versus-grid crossover; memory-policy scaling) and three new scientific tables (geometric means and independent-seed CIs plus median/IQR; comment-classified KKT/inversion failures; nine-grid completion counts). All derive from the frozen, hashed Experiment011 tensor; **no new benchmark**. [Successful visual generation #42719614790](https://github.com/heri-espino/trendestimation/actions/runs/42719614790) published archive branch `results/experiment011-visualization001-42719614790`. [Successful final PDF build #42720035896](https://github.com/heri-espino/trendestimation/actions/runs/42720035896) is archived at `artifacts/springer-empirical-pc08-42720035896/paper/builds/pc08/springer-empirical-42720035896/springer.pdf`, source SHA `632a32300435348c3af1c351273d760f8da66f7a`, PDF SHA-256 `d2a91de05c4399560efab435804ade3373900d2f39c18be18374452054b84044`, 702329 bytes, 16 pages. 7 numerical ingestion tests passed, no LaTeX errors/undefined refs/overfull boxes, and all 16 pages rendered and inspected. Details: [visualization001/FINAL_VERIFICATION.md](benchmarks/experiment011/pc08_empirical/visualization001/FINAL_VERIFICATION.md). The journal's conditional recommendation of spectral SVD for repeated, memory-feasible complete-criterion searches is unchanged; retained KKT and mapping caveats. Unverified authorship declarations require confirmation. Draft PR #126 remains **open/unmerged** and stacked on unmerged handoff PR #124. Do not merge or submit without authorization.

**LATEST Springer journal-language revision (2026-11-09; supersedes all earlier PDF pointers):** The manuscript in [draft PR #126](https://github.com/heri-espino/trendestimation/pull/126) has been academically rewritten to recommend spectral SVD as the **conditional preferred default for repeated, complete-criterion PLS smoothing-parameter selection**, subject to numerical validation and dense memory feasibility. The title/abstract/introduction/theory/computational design/results/reliability/discussion/conclusions and all captions are formalized; public-facing figure 2 and Table 1 use mathematical configurations rather than internal case names; the memory figure's internal study labels are removed. Original data and original detailed failure masks remain unchanged. Source-linked journal-facing figure/table: [publication001](benchmarks/experiment011/pc08_empirical/publication001/README.md) and [journal editorial verification](benchmarks/experiment011/pc08_empirical/publication001/EDITORIAL_VERIFICATION.md). Successful publication figure PC08 run [42654092416](https://github.com/heri-espino/trendestimation/actions/runs/42654092416); successful corrected robustness plot PC08 run [42654215335](https://github.com/heri-espino/trendestimation/actions/runs/42654215335). **NEW journal revision compiled on PC08 run [42654369909](https://github.com/heri-espino/trendestimation/actions/runs/42654369909)**, exact source commit \`0579c831df81b821f1920358092c9b522511fbe1\`, 16 pages, 514672 bytes, SHA-256 \`462a4cfb82e4bb290d85e38034f1485ce0983460645d3f8729d2008cbae48745\`. The rebuilt PDF and build proof are permanently archived at [artifacts/springer-empirical-pc08-42654369909](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42654369909), path \`paper/builds/pc08/springer-empirical-42654369909/springer.pdf\`. Existing seven unit tests pass, final LaTeX pass has no undefined citations/references, errors or overfull boxes, and all 16 pages were downloaded, extracted, rendered and visually checked; text has no "pilot", "smoke", Experiment011 or GitHub Actions mentions. This version removed an **unverified proposed coauthor attribution** pending actual author agreement; no claim about coauthor exclusion is made. Verify actual author roster, corresponding email, funding/conflicts and original raw-data access before submitting. The draft PR remains unmerged and no numerical experiment was rerun.

**LATEST Springer empirical robustness/PDF certification (2026-11-09; supersedes older 11-page PDF records below):** In draft [PR #126](https://github.com/heri-espino/trendestimation/pull/126), the canonical Springer \`paper/main.tex\` now contains the explicitly requested Cholesky KKT/grid reliability, matched single-vs-grid speedups and memory-policy discussion, illustrated by four additional vector figures (Figs. 5–8). The frozen Experiment011 source shows 9096 banded post-solve KKT rejection rows; nine 97-seed families succeeded for single-candidate both methods and on full grid for SVD, but banded full grid failed; 6336 inversion-error rows involve both methods. All counts are correlated timing/status rows, not independent failure events or high-precision certificates. The source-code 2 GiB cap with 40n² SVD allowance versus 16n(d+1) for two band buffers is explicitly *not observed RAM*. Figures/CSV/JSON generator and outputs are archived on [results/experiment011-robustness001-pc08-42642807292](https://github.com/heri-espino/trendestimation/tree/results/experiment011-robustness001-pc08-42642807292), with successful [PC08 run 42642807292](https://github.com/heri-espino/trendestimation/actions/runs/42642807292). The **NEW 15-page compiled PDF** is on [artifacts/springer-empirical-pc08-42643291205](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42643291205), [successful PC08 build 42643291205](https://github.com/heri-espino/trendestimation/actions/runs/42643291205), SHA-256 aad05992ae19f4d5db9c7c2ec1e1a4fcc67bb086c3465a645b472b70a4a859a8, 529793 bytes. Seven tests passed, final TeX pass was free of undefined references/citations and overfull boxes, and all 15 pages and new figures were downloaded/rendered/visually reviewed. Read [robustness001/RESULTS.md](benchmarks/experiment011/pc08_empirical/robustness001/RESULTS.md) and [robustness001/FINAL_VERIFICATION.md](benchmarks/experiment011/pc08_empirical/robustness001/FINAL_VERIFICATION.md). Raw files untouched; no new campaign, merge, journal submission or author-approval claim.

**Experiment011 robustness001 augmentation (2026-11-09; latest):** User requested explicit Cholesky failure locations and diagrams. Read [robustness results](benchmarks/experiment011/pc08_empirical/robustness001/RESULTS.md) and source [render.py](benchmarks/experiment011/pc08_empirical/robustness001/render.py). Frozen, unchanged Experiment011 tensor shows **9096 banded post-solve KKT rejection timing rows** (the implementation threshold is 1e-7), **2112 banded and 4224 spectral inversion-error rows** and 970 work-budget skip rows (776 naive/194 spectral; *not* recorded OOM). Nine case families, each with 97 seed indices, have 100% single-candidate status completion for both backends, but 0% full-grid Cholesky completion versus 100% SVD full-grid completion. Large n=1024/2048/4096,d=4 shared smoothness-inversion failures preclude any universal SVD-success claim. The spectral evaluator does **not** apply the identical banded KKT test: acceptance success is not a comparable high-precision accuracy certificate. SVD 5×float64-dense-matrix memory allowance 40n² bytes versus approximately 16n(d+1) for two banded arrays, under the explicit 2GiB dense-memory policy; this figure is a *code-policy model*, not observed RAM. New Figs. 5–8 and derived CSV/JSON ledgers generated and archived on [results/experiment011-robustness001-pc08-42642807292](https://github.com/heri-espino/trendestimation/tree/results/experiment011-robustness001-pc08-42642807292) with [PC08 Action #42642807292](https://github.com/heri-espino/trendestimation/actions/runs/42642807292). The same draft manuscript PR [#126](https://github.com/heri-espino/trendestimation/pull/126) is open and unmerged, stacked on PR #124. Figures and prose are included in the canonical sn-jnl manuscript; a **new PDF compile is requested**, and the older PDF from #42638070663 remains historical. Do not merge, alter tolerances, or rerun large experiments.

**Open draft manuscript PR #126 (do not merge):** https://github.com/heri-espino/trendestimation/pull/126 . It is stacked on the still-open PR #124 handoff branch; retarget after integration/review, do not merge or submit without approval. The newly built PDF source revision and verified artifact remain unchanged by these documentation-only updates.

**Final Springer build certification (2026-11-09):** The rewritten empirical paper compiled successfully on PCAG103A-08 in [Actions #42638070663](https://github.com/heri-espino/trendestimation/actions/runs/42638070663), using source revision 41e876224db79b79684df7bd9bbcf3a9fa6acb8c. The **new 11-page PDF** (409,890 bytes, SHA-256 7027b90867aad9bbeb431e9a4c6cb23ec79c26092686c4ea89e3dce9f27fee44) and final TeX logs/proofs are permanently on [artifacts/springer-empirical-pc08-42638070663](https://github.com/heri-espino/trendestimation/tree/artifacts/springer-empirical-pc08-42638070663). Seven regression tests passed. The PDF was downloaded, SHA-256 verified, rendered as all 11 pages and visually inspected (including table, all figures, references). Final TeX pass has no unresolved refs/citations or overfull boxes. See [FINAL_VERIFICATION.md](benchmarks/experiment011/pc08_empirical/FINAL_VERIFICATION.md) and [repaired derived evidence](https://github.com/heri-espino/trendestimation/tree/results/experiment011-springer-derived-42636962129). The manuscript remains **unmerged and unsubmitted** pending author/coauthor approval.

**New canonical Springer empirical handoff (2026-11-09; supersedes the old pending Windows status below):** Do not run Experiment011 again. The 2813-case-seed cumulative report is complete as a schedule but includes 57 failed jobs. A six-stage, SHA-256-verified audit on PC08 produced 92,679 measured/missing records and 76,220 complete, numerically admissible criterion timing rows. A corrected four-figure and data-table package is on [results/experiment011-springer-derived-42636962129](https://github.com/heri-espino/trendestimation/tree/results/experiment011-springer-derived-42636962129); see [pc08_empirical/README.md](benchmarks/experiment011/pc08_empirical/README.md) and [preflight run](https://github.com/heri-espino/trendestimation/actions/runs/42633415411), [analysis run](https://github.com/heri-espino/trendestimation/actions/runs/42636962129), [publication recovery](https://github.com/heri-espino/trendestimation/actions/runs/42637443986). The first produced comparison Fig. 2 was blank and is superseded by the repaired forest plot. All original raw files remain in the author Windows checkout and same-disk backup; no raw results were copied into GitHub. The new canonical paper/main.tex and two empirical sections are scoped to paper/springer-empirical-tensor-pc08; seven QA tests passed. A freshly compiled, visually inspected PDF and manuscript PR remain the next steps; do not merge, submit or change any separate CSDA/NGSIM paper.

# Start here — publication split and the next Experiment011 Windows run

**Experiment011 completion update (2026-11-09):** The author reports **2813/2813 case-seed jobs recorded, remaining 0**, on the Windows VM. Read the [completed-campaign handoff](benchmarks/experiment011/handoff/COMPLETION_HANDOFF.md) and [Springer analysis prompt](benchmarks/experiment011/handoff/SPRINGER_ANALYSIS_AGENT_PROMPT.md) before following older pending-run instructions. Final raw data acquisition, verified backup and numerical/timing analysis remain pending; GitHub still has only the inspected 2338-job checkpoint. Preserve local raw files and use the documented no-automatic-publication backup procedure. These observations include 24/1/12-worker phases and must not be pooled as isolated-latency measurements.

## Paper C new research question (2026-11-05)

See [extrapolation research handoff](ngsim-jerk-case-study/notes/EXTRAPOLATION_RESEARCH_HANDOFF.md),
[fit-versus-continuation proof](ngsim-jerk-case-study/notes/EXTRAPOLATION_DECOMPOSITION.md),
[mu policy catalogue](ngsim-jerk-case-study/notes/MU_POLICY_CATALOG.md),
and [planned factorial ablation](ngsim-jerk-case-study/notes/EXTRAPOLATION_ABLATION_PLAN.md).
The distinctive **hypothesis** is a training-derived nonzero
jerk reference at d=3 with separate local polynomial continuation,
not first-in-history PLS forecasting: Biessy (2025 online/2026
volume) already develops WH extrapolation. At fixed S the mu
difference has an exact decomposition into fitted-trend and
continuation contributions. Only existing `zero` and `sample`
mu policies are currently implemented. **No future Paper C
experiment has been run**. Preserve its original pilot and do not
confuse this independent workstream with the Windows Experiment011
algorithm timing study below.


## Paper C annotated literature review (2026-11-05)

The user requested **Markdown annotations and a merged repository record**,
not an image. Read [Paper C literature index](ngsim-jerk-case-study/notes/README.md),
[comparison](ngsim-jerk-case-study/notes/LITERATURE_REVIEW.md), and
[math observations](ngsim-jerk-case-study/notes/MATHEMATICAL_NOTES.md)
before future NGSIM study edits. Source notes distinguish uploaded
Marczak/Cao/Zhu PDFs, the Tang arXiv source, Fan's published abstract
and the existing Guerrero/Cortés-Toto extracted literature.
No evidence has been added to the five-vehicle pilot and no broader
originality claim has been established. This does not change Experiment011
or any other paper's research scope.


## Manuscript compilation workflow (2026-11-04)

Editorial [PR #112](https://github.com/heri-espino/trendestimation/pull/112) was merged into `main` at `9b64b244`. An independent PC08 manuscript-only workflow is documented in [BUILD_ON_PC08.md](BUILD_ON_PC08.md). It compiles five active and two historical LaTeX entrypoints on the named university Windows runner using the existing `trendestimation` Conda Python and preinstalled TeX. Run it manually; it does **not** run Experiment011 or update measured results. Each execution archives PDFs, LaTeX logs and SHA-256 provenance to an isolated results branch rather than `main`. A first successful PC08 run is still required before claiming that all sources compile.

Updated: 2026-11-04 (America/Mexico_City). This is the compact session-continuation
record requested by the author before a context reset. Read this, root
`AGENTS.md`, `AI_HANDOFF.md`, `PUBLICATION_MAP.md`, `SPRINGER_READINESS.md`, and
`benchmarks/experiment011/{AGENTS.md,README.md,cases.json}` before acting.
The case file specifies the executable design; earlier 21-case and full-factorial
notes are historical. Do not expand the experiment or change its algorithms
as part of resuming this session.

## Parallel manuscript editorial review — November 4, 2026

A separate **draft** [PR #112](https://github.com/heri-espino/trendestimation/pull/112) proposes prose improvements and two mathematical clarifications across the manuscript portfolio. Read [EDITORIAL_LITERATURE_AUDIT.md](EDITORIAL_LITERATURE_AUDIT.md) for the source-to-claim ledger, tested CV leverage correction, and remaining primary-source checks. This editorial work has **not** run Experiment011, replaced numerical results, recompiled every paper or authorized submission. The four-paper split and pending 29-case Windows protocol are unchanged. Do not merge this editorial PR without review and author approval.

## Integration update — November 4, 2026

The author explicitly authorized merging and repository cleanup. The integration
PR consolidates the previously open research PRs while preserving their history.
After integration, use `origin/main` for the next results worktree. The four-paper
split, 29-case design and pending Windows pilot are unchanged. See
[REPOSITORY_CLEANUP.md](REPOSITORY_CLEANUP.md) for the audit and conflict decisions.
The pre-integration PR/branch statements below are historical provenance.

## Immediate state and next action

- Repository: `https://github.com/heri-espino/trendestimation`.
- Active preparation: **open, unmerged PR #110**, branch
  `paper/springer-implementation-experiment011`. Inspected source head:
  `d3782571983724e66fb081cd1f371761301b2f17`. This handoff is a later
  documentation update on that branch; fetch its current tip before continuing.
- At inspection, PR #110 targets `main` at
  `54e00c2d11e29e8fff2ee5deadb5ca17aa39e851`.
- **User is blocked before the first Windows parallel-series run.** They ran
  `campaign.py` from `C:\Users\175199\trendestimation`, and Python reported
  `[Errno 2] No such file or directory`. Their `git pull` fetched the preparation
  branch but left their current checkout without that file. The transcript does
  not establish which branch was checked out. Fetching an open PR branch does
  not put its files into the current working tree.
- Resolution: create a separate results worktree from the preparation branch,
  use the existing Conda environment and that worktree's `src`, then execute the
  exact small pilot below. Preserve the user's original checkout and results.
- **No successful Windows Experiment011 run was provided in this session.**
  The failure occurred before Python could load the benchmark. Do not describe
  the planned 16/32-worker runs, d=4 pilots, or larger confirmations as measured.
- The author approved the focused Experiment011 study and asked for d=4,
  n=1024/2048/4096, plus optional parallel independent small-series computation
  on their 32-logical-processor machine. They explicitly liked the rest of the
  existing design. The 252,000-cell historical factorial is not the active task.
- This update preserves decisions and reproduction instructions; it does not
  launch the Windows campaign, alter `cases.json`, change solvers, or merge PRs.

## Scientific ownership of the manuscripts

| Track | Canonical source | Contribution and boundary | Current continuation |
|---|---|---|---|
| CSDA A | `paper/csda-spectral-smoothness/` | Spectral formulation, smoothness normalization, numerical reliability, shift-free reconstruction, high-precision evidence | Preserve; do not absorb into the timing paper |
| CSDA B | `paper/csda-computational-costs/` | Amortized operation/storage bounds, complete-criterion costs, selected inverse, conditional algorithm crossover; a bounded timing/jerk illustration provides context | Open PR #109, `paper/csda-computational-theory`; inspected head `4353e61a63683f4d0f199852c4fe4069d70cd289` |
| Springer Computational Statistics | `paper/main.tex`, `paper/sections/` | Implementation, actual measured milliseconds/seconds, caching, full-criterion numerical validity, reproducible latency and separate throughput experiments | Experiment011 on PR #110; results-driven manuscript rewrite follows validated Windows data |
| NGSIM application | `paper/ngsim-jerk-case-study/` | Real vehicle-position trajectories, d=3 jerk proxy, training-derived mean, estimated trend and separately constructed forecast with chronological holdouts | Preserve data/provenance and application claims separately |

`paper/computational-statistics-submission/` is a preserved historical **SN
Computer Science** draft. It is distinct from the canonical Springer
**Computational Statistics** source `paper/main.tex`. Preserve the Springer
`sn-jnl` and Elsevier CSDA templates in their respective manuscripts.

The latest CSDA B revisions are on PR #109, not necessarily in `main` or this
branch: redesigned core/hybrid tables, explicit conditional method-choice
discussion, theoretical regime and amortization figures, a matched timing
illustration and a contextual NGSIM figure. Inspect that branch before editing
it. Reused evidence must be attributed; theory, precision, runtime, and physical
forecasting are separate scientific questions, not interchangeable novelty.

## Approved Experiment011 design

`paper/benchmarks/experiment011/cases.json` has **29 cases: 2 smoke, 15 pilot,
12 confirm**. Preserve the original 21 and the eight approved additions:

| Additional cases | d | M | Complete-criterion methods |
|---|---:|---:|---|
| `pilot_{gcv,cv}_n256_d4_m100` | 4 | 100 | spectral SVD and banded Cholesky |
| `confirm_{gcv,cv}_n1024_d4_m100` | 4 | 100 | spectral SVD and banded Cholesky; explicit 750,000,000-unit work cap |
| `confirm_{gcv,cv}_n2048_d4_m100` | 4 | 100 | banded Cholesky only |
| `confirm_{gcv,cv}_n4096_d4_m100` | 4 | 100 | banded Cholesky only |

Braces in the table denote two case names, not literal CLI syntax. Confirm
cases require `--allow-confirm` and should follow review of smaller pilots.
Banded-only large-n times establish scaling observations, not SVD superiority
or independent cross-method numerical parity. They do not prove dense methods
impossible on all hardware; they reflect this predeclared resource design.

The targeted cases cover d=1,2,3,4, n=64 through 4096 selectively, M=100/1000/
10000 selectively, zero and separately labeled conditional data-derived means,
CV/GCV/AICc/MLE, low-amplitude smoke and mostly high-amplitude pilots. They are
not a Cartesian product; BIC, d=5/6, fixed mu=0.15, M=100000, and very large n
remain in historical studies/indexes rather than this selected case list.

The serial `campaign.py run` evaluates four workloads for one case/block:
one S/one series, full S-grid/one series, one S/multiple series, and full
S-grid/multiple series. One S is 0.5; a full grid is `{j/M: j=1,...,M}`,
including exact S=1. Both `direct_s` and `mapped_lambda` use the same candidates:
on-demand S-to-lambda mapping versus pretranslation/reuse, not two continuous
optimization algorithms. Pilots/confirmations plan blocks 0,1,2 with two
repeats per block, independent seeded inputs and rotated method order; smoke
has one block/repeat. The primary outcome is **computing time, not RMSE**.

Serial outputs go to `runs/<tag>/<case>/blockNNN/`. Existing Experiment006
`run_slice` supplies the complete-criterion computation; Experiment011 admits
n=2048/4096 only inside its temporary input-admission context. Do not edit the
historical Experiment006/008 factor levels or pull in the open Experiment010
runner stack merely to execute this campaign.

## Exact next Windows run: fresh results worktree

Run this in **PowerShell** from the existing university checkout. The chosen
worktree and result branch are new names; if either already exists, inspect and
resume it or choose a new sequence. Do not delete, reset, or force-push it.
Native-command exit checks prevent accidentally continuing in the old checkout.
No package installation is needed: the existing non-admin Conda environment is
`trendestimation` (not `trend-estimation`).

```powershell
Set-Location "C:\Users\175199\trendestimation"
git fetch origin
if ($LASTEXITCODE -ne 0) { throw "Git fetch failed." }

git worktree add -b results/experiment011-PCAG103A08-parallel001 "C:\Users\175199\trendestimation-springer-exp011-parallel001" origin/main
if ($LASTEXITCODE -ne 0) { throw "Worktree creation failed; inspect existing paths/branches before continuing." }
Set-Location "C:\Users\175199\trendestimation-springer-exp011-parallel001"

conda activate trendestimation
if ($LASTEXITCODE -ne 0) { throw "Conda activation failed." }
$env:PYTHONPATH = (Join-Path (Get-Location).Path "src") + [IO.Path]::PathSeparator + $env:PYTHONPATH
if (-not (Test-Path "paper/benchmarks/experiment011/campaign.py")) { throw "Wrong checkout: Experiment011 is missing." }

python -m unittest discover -s paper/benchmarks/experiment011/tests -v
if ($LASTEXITCODE -ne 0) { throw "Experiment011 checks failed; preserve the output and review before timing." }

python paper/benchmarks/experiment011/campaign.py parallel-series --case pilot_gcv_n64_d1_m100 --run-tag PCAG103A08_parallel001 --block 0 --series-count 16 --series-workers 16
$experimentExitCode = $LASTEXITCODE

# Archive available rows/checkpoints even if the numerical run failed.
git add .
if ($LASTEXITCODE -ne 0) { throw "Result staging failed; keep the worktree." }
git commit -m "experiment011: archive Windows 16-series 16-worker GCV pilot and QA"
if ($LASTEXITCODE -ne 0) { throw "Result commit failed; inspect and preserve the run before pushing." }
git push -u origin results/experiment011-PCAG103A08-parallel001
if ($LASTEXITCODE -ne 0) { throw "Result push failed; keep the worktree and retry archival." }
if ($experimentExitCode -ne 0) { throw "Benchmark failed; review the preserved manifest/checkpoints before another run." }
```

This runs **one small GCV case**, n=64,d=1,mu=0,high amplitude, with naive
inverse, spectral SVD, and banded Cholesky. Six method/repeat groups run in
sequence; within each group up to 16 processes handle 16 independent series.
Each worker uses one BLAS thread and evaluates both one-S and M=100 grid
workloads under both mapping policies. Expected complete coverage is
`3 methods * 2 repeats * 16 series * 2 workloads * 2 policies = 384 rows`;
this is an expectation, not a successful-result count. Read `parallel_qa.json`
and all statuses before calling it valid.

Output: `paper/benchmarks/experiment011/runs_parallel/PCAG103A08_parallel001/
pilot_gcv_n64_d1_m100/block000/`, including `parallel_manifest.json`,
`parallel_raw_times.csv`, `parallel_method_wall.csv`, `parallel_qa.json`, and
per-series worker checkpoints. Existing run paths refuse overwriting. Interrupted
outputs need a fresh tag for a new run; no automatic resume is promised.

Parallel mode is limited to n<=256,M<=1000,2<=R<=32,workers<=min(R,32).
Each process privately constructs mapper/factors; it does not share the serial
R-series cache. `group_elapsed_wall_s` covers a whole method/repeat group,
including both workloads/policies and process scheduling. Per-row setup is
attributed repeatedly; summing those rows is not group wall time. Keep this
throughput data separate from serial `runs/` and `analyze.py`. To compare 8,16,
32 workers later, hold total series count fixed (for example R=32), use new
tags and identical blocks, and vary only worker count; do not infer scaling by
changing both R and workers simultaneously.

## Evidence already available and limits

- Hosted process-pool QA: Actions `41796045403`, archive
  `runs_parallel/parallel_gha_41796045403/smoke_gcv_n64_d1_m100/block000/`.
  Manifest: source `88e7c60b67823a0ab96d71515765277fa3dfa05f`, Linux,
  3 independent series, 2 workers, 1 repeat. QA: **36/36 ok**, 24 paired
  comparisons, zero issues. This is not the Windows 16-worker pilot.
- Hosted serial smoke: Actions `41767817861`, 24/24 ok, 16 paired comparisons.
  Historical plan counts such as 187 eligible/5 budget-exceeded describe the
  original 21-case plan only; regenerate the checksum-versioned current plan
  rather than presenting those counts as the 29-case plan.
- At inspected preparation head `d378257...`, PR-triggered Actions
  `41796403299` (CI) and `41796403260` (lightweight benchmark smoke) completed
  successfully. Recheck the current commit rather than carrying this status
  forward to later changes.
- Experiment010 matched one-worker BIC reference: 48 real rows, one n64/d1
  setting, two repeats; frozen reference CSV in Experiment011. Its original
  branch is linked in `PUBLICATION_MAP.md`. Main's different 48-row table mixes
  eight-worker SVD/naive and one-worker CHOLMOD and cannot establish a matched
  ranking. Preserve both datasets with their provenance.
- Float64 selected-S/score agreement is parity, not independent forward-accuracy
  certification. High-d/high-S validity still requires appropriate independent
  numerical review. Invalid, partial, skipped or undefined cells cannot win.
- mu=data is the observed difference mean and the CV formula is conditional
  plug-in, not fully refitted leave-one-out CV. MLE absolute scores may have a
  lambda-independent normalization offset. CHOLMOD+banded diagnostics is a
  hybrid and must include both costs. Attributed serial cold time is not a
  fresh OS-process start for every repeat.

## Continuation checklist and ownership

1. Fetch/inspect current PR heads and any newly pushed Windows result branches.
   Read this handoff first; never infer Windows completion from a hosted smoke.
2. Help the author execute the worktree command above. Verify raw coverage,
   method/repeat wall times, numerical QA, environment and source hashes; record
   the actual result branch/commit in `SPRINGER_READINESS.md`.
3. Continue the approved small serial CV/GCV cases, including the d=4 n256
   pilot, on an idle machine with one BLAS thread. Archive each independent
   block before continuing. Then inspect opted-in confirm cases; no blanket
   factorial launch. Parallel throughput is optional, separate evidence.
4. Engineering owns controller/QA changes; Windows measurement owns new result
   directories; analysis owns derived tables/figures; independent QA reviews
   admissibility and claims. `SPRINGER_AGENT_BRIEF.md` has the full scopes.
   These are handoff roles, not a claim that persistent agents are running.
5. Aggregate only comparable serial data with existing `analyze.py`; naive
   speedups require an actually measured valid naive pairing (not available in
   every selected case). Uncertainty uses independent blocks, not grid points.
6. Rewrite/compile the Springer manuscript after data validation. Keep CSDA B's
   novelty and NGSIM forecasting claims separate; retain figures/source/data in
   Git and update handoffs. Journal declarations/coauthor approval remain open.
7. Commit/push completed work. Preserve all old results and concurrent branches.
   The author authorized repository integration on November 4, 2026. Future
   unrelated merges still require authorization.

## Verification of this documentation update

- `PYTHONPATH=src python -m unittest discover -s paper/benchmarks/experiment011/tests -v`:
  **22 tests passed** on the inspected source, including design, size admission,
  numerical-status auditing, naive pairing, block independence, and parallel
  coverage/resource rules.
- The exact pending 16-series/16-worker CLI invocation above was accepted with
  `--dry-run`; metadata confirmed the three methods, two repeats, one BLAS
  thread per worker, separate parallel archive, and `status=not_measured`.
- `git diff --check` passed. Experiment cases, numerical source, and previous
  raw measurement archives are unchanged by this handoff update.
- PowerShell itself and the Windows benchmark were not executed in this Linux
  session. These checks validate the CLI contract, not new runtime evidence.

Suggested next-session instruction: "Read `paper/SESSION_HANDOFF.md` on
`paper/springer-implementation-experiment011`, inspect new result branches,
and continue the approved Experiment011 Windows pilot. Preserve the four-paper
split and the 29-case scope."
