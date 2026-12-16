# Scholarly prose revision — CSDA Part I

Base: `e6d66d4c232c0079cd7d1beac6d5017879f13002` on `research/csda-I-experiment027-large-samples`. Scope: active single-column manuscript, excluding archival variants and Supplement. This is an editorial revision, not an experiment. No timing, fit, grid, plot, table, algorithm or numerical archive has been regenerated.

## Revision

- Abstract and introduction: direct research problem, literature and four consolidated contributions (previously seven).
- Model and smoothness: streamline spectral derivations, retain difference-order interpretation, endpoints, bijection, inversion and log-coordinate sensitivity.
- Criteria and curvature: compress elementary leverage explanations and remove repeated defensive scope statements; retain fixed-reference deletion, BIC divergence, SURE fixed-penalty unbiasedness, boundary admissibility, nonconvexity and algebraic stationarity.
- Computational sections: direct spectral requirements and work bounds; concise grid-refinement description, retaining the finite-grid limitation.
- Numerical sections: retain all 6,510 searches, 1,627,500 criterion scores, 5,208 paired agreements, all measured discrepancies and runtimes, and the empirical-reference protocol. Consolidate interpretation and streamline captions.
- Discussion: synthesize results and consolidate limitations; preserve the previously requested optimization and precision-weighted PLS extensions, including the displayed weighted objective.
- Declarations: concise pending placeholders for unconfirmed CRediT, funding and competing interests. Existing AI disclosure retained. Reproducibility and availability remain pending.

## Representative before and after

| Location | Before | After |
|---|---|---|
| Abstract | requires repeated criterion evaluation, not merely trend estimation | We develop a spectral framework for smoothing-parameter selection |
| Introduction | These distinctions specify the scope of our formulation rather than asserting priority. | Removed; attribution is stated directly. |
| Smoothness | not a proof of optimization supremacy | Removed; order-specific inverse penalty is stated directly. |
| Criteria | entrywise square of V, not a matrix product | B is defined by the Hadamard product. |
| Spectral cost | not universal computational superiority | Spectral preparation is reusable across penalties, criteria and series, and supports scalar smoothness inversion. |
| Benchmark | rather than errors relative to an exact-arithmetic solution | Both discrepancies are relative to the two-sided SVD. |
| Conclusion | rather than a general ranking of their statistical performance | Direct synthesis and specific future research. |

## Source audit

Approximate counts from the abstract and 13 changed included TeX files. Strip comments, displayed equations, inline dollar math, and simple TeX command arguments, then count word-like ASCII tokens and case-insensitive expression matches. This is an approximate source-prose diagnostic, not a rendered PDF word count; table fragments, compound terms and commands may affect the count. The unchanged reproducibility placeholder and bibliography are excluded.

| Source | Before words | After words |
|---|---:|---:|
| Abstract | 246 | 200 |
| Introduction | 849 | 512 |
| Model | 562 | 421 |
| Smoothness | 733 | 476 |
| Criteria | 1290 | 708 |
| CV curvature | 405 | 329 |
| Spectral computation | 250 | 185 |
| Computational cost | 764 | 589 |
| Refinement | 157 | 125 |
| Beta example | 216 | 150 |
| Benchmark | 860 | 769 |
| Empirical reference | 447 | 366 |
| Discussion | 1040 | 575 |
| Declarations | 283 | 185 |
| **Total** | **8102** | **5590** |

Approximate reduction: 31.0%. Expression counts: standalone "not" 80 → 7; "rather than" 18 → 0; "instead" 7 → 0. Necessary negations remain, including nonconvexity and disclosure statements.

Checked the original and revised sources: 58 displayed equation or display-math blocks remain byte-for-byte identical; label lists and graphics/input references remain identical in every changed source. The inline linear-example tabular environment is unchanged. All cited bibliography keys remain represented across the manuscript; two redundant individual citations (Hall–Marron in curvature; Biessy in spectral preparation) were consolidated into existing citations elsewhere. The benchmark table input files, figure files, numerical records and bibliographies are untouched. These source-level checks are not independent mathematical or experimental validation.

## Build and review

A branch-scoped compile-only PC08 workflow verifies the frozen logarithmic figure hashes, compiles with pdfLaTeX and BibTeX, checks references, STIX fonts, column margins and float placement, and archives the source-matched PDF and log on success. It uses the existing manuscript-compile concurrency group and does not merge any branch. The previously committed PDF remains an older source-matched artifact until this workflow succeeds. Human visual review and author confirmation of declarations and reproducibility are outstanding.

No journal submission or automatic merge.
