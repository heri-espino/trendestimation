# Contribution audit — Part I

Base: 23f38b035c3418f00f3580b5233309ac7fa56944 (includes merged PR #188). Review basis: the author's uploaded 16-page main (8).pdf, active manuscript sources, library core.py/criteria.py and Experiment014/015 documentation. No exhaustive priority claim.

| Contribution | Evidence |
|---|---|
| Shift-free nonzero reference | Proposition 2, Corollary 3; library core.py |
| Normalized smoothness, strict concavity/convex inverse and brackets | Theorem 4, Propositions 5–6; library inverse solvers |
| Unified five criteria, fixed-reference deletion, SURE | Proposition 8, sections 3.2–3.3; SURE is benchmark code, not a public library selector |
| Endpoint evaluation and residual BIC pathology | Proposition 7, section 3.4; direct leverage complements |
| CV gradients, curvature and algebraic stationary points | Proposition 9, sections 3.5–3.6; library criteria.py |
| Right-only SVD and workload accounting | Sections 4.1–4.2; right-only backend is experimental, not the library default |
| Matched computational benchmark | Experiments014/015: 450 primary and 90 relaxed searches, 135,000 scheduled scores (not all completed); SURE separate execution |

The shared-scoring bound is an analytical refinement under explicit common-grid reuse, not a measured new backend. Final reconstruction is distinguished from scoring, and output trend storage excluded from the streaming bound. No new experiment number is needed for this editorial-only revision. Joint order selection and extrapolation remain illustrative. Existing author declarations and all experimental artifacts remain intact. Build only using the scoped workflow; confirm source commit, frozen hashes, citations, layout, fonts and float positions; inspect rendered pages before any merge. Do not submit.
