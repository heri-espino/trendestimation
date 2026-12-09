**Experiment002 completed (2026-12-09):** PCAG103A-08 run #48423092653 succeeded; seven output tests passed; STIXGeneral embedded. Source SHA a4fb39d9f593da9b8563c5237dccde592c856d43; results branch results/csda-I-experiment002-pc08-48423092653-a1. Preserve Experiment002 outputs and do not rerun it or Experiment001 without explicit authorization. The paper section consumes the generated table, findings and vector PDF. Forecast regularization is only proposed, not implemented. Part II and the weighted manuscript remain unchanged.

**Experiment002 author authorization (2026-12-09):** Run the extended numerical illustration on PCAG103A-08. Preserve Experiment001 and assert the original 64 training observations, seed-32 realization and first eight held-out forecasts match. Add nine new held-out observations, orders d=0,...,5, and the 17-step continuation to x=8. Use AwesomeFigures STIXGeneral. Keep CV selection training-only. Archive scripts, raw CSVs, figures, manifest and QA on the unique results branch, then review before merging. See experiments/experiment002/README.md. This authorization supersedes the earlier no-rerun note only for Experiment002; do not rerun Experiment001 or unrelated experiments.

**Smoothness-first model (author request):** Introduce s as the primary modelling parameter, define Lambda as the inverse normalized trace function immediately after the objective, and treat s=1 by a constrained fit. Use equivalent lambda notation for spectral algebra and criterion derivatives. Preserve all labels, endpoint admissibility and frozen data; no experiments rerun.

**CSDA literature audit:** See CSDA_LITERATURE_AUDIT.md. Preserve explicit comparison with Garcia's cosine-transform PLS/GCV and the distinct scope of spline/forecasting references; do not claim priority or equivalence from abstract-only comparisons.

**Current author-approved title:** Spectral Methods for Smoothing Parameter Selection in Penalized Least Squares. Preserve this title and the shorter running header in Part I; rebuild only from frozen assets.

**Abbreviation style (author request):** Expand technical abbreviations at first use independently in abstract and main text. Use Title Case for their full names throughout Part I (e.g., Penalized Least Squares, Ordinary Least Squares). Preserve formulas, numerical assets and bibliography titles; no experiments rerun.

**Experiment001 author authorization:** Run only the new order-selection and eight-step forecast illustration on PCAG103A-08 using AwesomeFigures STIXGeneral. Preserve original sine data and previous selector section; archive new outputs in results branch, review before merging. See experiments/experiment001/README.md.

**Focused Part I:** No typeset appendix or code listing. Preserve the original witness, all scripts, results and full source in the repository; see REPRODUCIBILITY.md. Use the pinned, validated CV implementation commit, distinguish right-only algebra from the current full-SVD software and do not claim exact global selection.

**2026-12-09 compact Part I direction:** User requests grid followed by local refinement and a shorter banded comparison. Preserve the full original sources and PDF in history and archive; only compact main text is reduced. See COMPACT_REVISION.md. Do not rerun experiments or alter other manuscripts; no global certificate or unavailable CV solver claims.

# Numerical theory manuscript

Read README and root/paper AGENTS. The 20-page unified source is the historical baseline, not a companion publication. Preserve all other papers and empirical archives. Do not rerun experiments. Keep all proofs, landscape tables, author metadata and references. No Gaussian likelihood or empirical implementation/timing results in this article. Compile and verify only; authors must review novelty and declarations.

CV addendum: preserve the exact rational counterexample, the certificate and code listing, all original deterministic sections/tables, the rendered CV profile, and its CSV/JSON provenance. Run only the deterministic illustrative renderer and manuscript build; no benchmarking. Do not equate nonconvexity with multimodality or a local optimizer with a global certificate.

Preserve both CV examples. The noisy-sine renderer is a fixed pedagogical illustration; retain its CSV/JSON and distinguish numerical stationary-root detection from exact global certification. Only rebuild the numerical paper.

Algebra-first revision: keep Section 5 as the sole main-text illustration; preserve exact witness and prior arithmetic in appendices, historical four-point listing in the source archive, and both landscape tables. Execute the actual library listing with repository src on PYTHONPATH; do not change library APIs or benchmarks. No universal nonconvexity or exact global claim for noisy sine.

Selector comparison: keep this a single selected illustrative realization. Preserve the original CV example and appendix certificates, the archived comparison code and CSV, generated JSON, figure and fit/risk CSVs. Do not claim general superiority, an unrestricted residual-BIC minimizer, or a global certificate from the finite scan. SURE known variance is a distinct criterion; no changes to library API or other manuscripts.

Spectral-lineage clarification: preserve the explicit distinction between sampled-value spline penalties, discrete Gram eigenanalysis, direct SVD, and optional rank truncation. The same discrete full eigendecomposition gives exact equivalent scores and reuse; direct SVD avoids explicit Gram formation, not a new shrinkage law. Keep claims scoped to the combined exact fixed-reference, smoothness-indexed criterion framework; priority of that combination remains subject to literature/coauthor review.
