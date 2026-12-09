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
