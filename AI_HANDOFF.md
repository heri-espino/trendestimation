# TrendEstimation — architecture redesign handoff

Status: fork topic branch established; initial finite-difference operator separation completed and 855 existing tests passed. Further implementation and validation pending.
Maintainer-approved scope: comprehensive redesign for the first stable public version, with no requirement for backward-compatible historical APIs.

## Repository boundary

- **Canonical upstream repository:** https://github.com/trendestimation/trendestimation
- **Writable development repository:** https://github.com/heri-espino/trendestimation, only the designated topic branch.
- **Development branch:** `refactor/v1-architecture`
- Canonical baseline: `127ba60563af3e707b38887e0b6762852cc0bde8` (main).
- **Historical research reference:** https://github.com/heri-espino/trendestimation, including its main and historical branches, which remain read-only.
- Research main at kickoff: `afd0043d88b23b9834a828055104d652545e14bb`. Relevant research branches and immutable result commits may be consulted.
- Never modify its main or historical branches, merge, delete branches, or otherwise change its historical work; the designated topic branch alone is writable. Do not bulk-copy its manuscripts, results, confidential datasets, machine-specific paths or workflows into this public package.
- Preserve both repositories' main branches and the alpha release history. Work on the named fork topic branch only; commit and push independently verifiable changes. Do not force-push, merge, change release version, tag a release, publish to PyPI, or deploy GitHub Pages without distinct maintainer approval.
- Read AGENTS.md for the existing package's scientific and release constraints. This handoff authorizes architectural and public API redesign, not silent changes to scientific semantics or expansion into unreviewed research.

## Objective

Build a standalone, mathematically rigorous, modular, extensible, documented and reproducible scientific Python package for finite-difference penalized least-squares trend estimation. Favor correctness, clarity, numerical reliability and explicit interfaces over backward compatibility. Distinguish established implementations from experimentally validated features and theoretical proposals.

## Phase 1 — reconnaissance and baseline

Inspect README, AGENTS, SMCCA_REFOCUS, RELEASING, package metadata, all modules, tests, benchmarks, docs, examples, workflows and existing branches. Review the research repository selectively, including manuscripts, research handoffs, experiments and archived results, without writing to it. Produce an architectural audit with dependency structure, public API inventory, mathematical contracts, duplication, numerical weaknesses, undocumented assumptions, missing validation and proposed migration plan. Run and record baseline lint, tests, docs, build and package checks in an isolated environment before refactoring. Never invent benchmark results.

## Phase 2 — architecture and scientific contracts

Adopt a coherent src layout under src/trendestimation with appropriate cohesive submodules for:
- finite-difference operators; models/results; numerical solvers;
- smoothness parameterization and inversion; statistical selection criteria and optimization;
- explicit conditional forecasting/extrapolation; diagnostics; typing and informative exceptions.

Keep separate high-level convenience APIs and transparent low-level mathematical components. Design a consistent public API, result objects, validated array shapes, clear input and reference semantics, no unexpected mutation, and cache reusable spectral preparation only when compatible. Prefer functional composition, high cohesion, low coupling and a modest dependency graph; avoid over-engineered inheritance or artificial micro-modules.

Preserve and test the PLS objective ||y - tau||^2 + lambda ||D_d tau - mu*1||^2, admissible integer orders 0 <= d < n, finite-difference ranks and polynomial nullspaces, lambda=0 and infinity limits, normalized smoothness (n - tr(H))/(n-d), and Guerrero's original n-denominator index. Distinguish zero, fixed nonzero, and observed-difference plug-in references; EDF and plug-in likelihood remain conditional where appropriate. Classical CV/GCV/AICc/BIC require fixed numeric mu unless a different criterion is explicitly derived and independently validated. Classical LOOCV is not chronological forecast validation. Do not claim a finite candidate search certifies global optimality.

Retain the validated spectral SVD, eigendecomposition and fit-only structured backends; evaluate selective migration of right-only SVD, Gram methods, banded methods, analytical derivatives, joint-order/smoothness selection and numerical optimization from the research history. For each candidate, identify its original file and immutable source commit, formulation, assumptions, shape contracts, stability and complexity; independently validate it before promotion to supported API. Do not introduce rolling-origin forecast-optimal smoothing, calibrated intervals or manuscript-specific applications without separate scientific review and maintainer approval.

Pay particular attention to cancellation, overflow, underflow, ill-conditioning, high orders, leverage complements, stable reconstruction with nonzero references, fixed versus estimated references, admissible criteria, and endpoint inversion. Compare against independent direct/refit, high-precision or symbolic reference calculations as appropriate; agreement between two floating-point implementations alone is not proof of accuracy.

## Phase 3 — software engineering and testing

Follow PEP 8/257, NumPy-style scientific docstrings, meaningful names, type annotations, explicit validation, informative exceptions and portable filesystem handling. Avoid wildcard imports, circular dependencies, repeated algorithms, concealed failures, unexplained constants and silent corrections. Use Ruff, Pytest, and appropriate static checking where beneficial.

Preserve important scientific regression cases. Build unit, integration, regression, property-based, numerical accuracy, boundary, cross-backend and end-to-end tests, covering multiple sizes, orders, references, penalties and conditioning regimes. Verify operator ranks/nullspaces, equivalence to independent direct solutions, smoothness endpoints/monotonicity/inversion, derivative agreement, exact supported leave-one-out refits, EDF and inadmissible criteria. Explain tolerances rather than relaxing them to pass. Keep correctness separate from performance: timing experiments must record machine/software provenance and be numbered sequentially with rationale, instructions, results and next steps.

## Phase 4 — documentation and packaging

Build professional Sphinx documentation with installation, quickstart, mathematical foundations, precise notation, API reference, algorithms, complexity, numerical stability, examples, limitations, reproducibility and contributor guidance. Execute every example. Distinguish public API from internals and experimental functionality; avoid exaggerated claims.

Use standard pyproject.toml, minimal runtime dependencies, separate optional plotting, docs, development/testing and benchmarking extras, and portable environment.yml. Core numerical functionality must not depend on AwesomeFigures or plotting. Install and import cleanly without manual PYTHONPATH, build and test wheel and source distribution, and preserve license and citation metadata. Keep version at the current pre-release until the maintainer authorizes a change.

## Phase 5 — reproducibility and release candidate

The eventual independent paper-reproduction repository will vendor a validated, immutable snapshot of this library and AwesomeFigures under src/, with paper-specific experiments and reproducible environment kept separate. Do not couple library APIs to one manuscript. Preserve scientific outputs and identify the exact commits/configurations used in each result. Follow FAIR4RS and reproducible scientific software practices.

Run in an isolated clean environment:
    python -m pip install -e ".[dev,docs,plot]"
    python -m ruff check src tests
    python -m pytest -q
    python -m sphinx -n -W --keep-going -b html docs build/site
    python -m build
    python -m twine check dist/*

Adjust extras only if the redesigned metadata documents equivalent commands. Exercise relevant Linux, Windows and macOS CI and optional backends; validate fresh wheel installation and examples. Record actual test counts, failures, warnings and limitations. Build source and wheel artifacts; do not publish them or automatically merge.

## Acceptance and deliverables

- Architectural audit and final report; intentional public API and migration report.
- Modular code, comprehensive tests and independent mathematical/numerical evidence.
- Updated README, AGENTS, AI_HANDOFF, CHANGELOG, citation/release/contribution metadata, docs, examples, environment specification and validation instructions.
- Sequential experimental records and selective-migration provenance; no fabricated results or secrets.
- Clean-install, lint, tests, docs and package-build evidence; wheel and sdist.
- Draft pull request from the fork topic branch to canonical main, with changes, review checklist, scientific regression evidence, remaining limitations and exact validation commands.

A release candidate is not complete until every critical gate has passed or an unresolved blocker is expressly documented for the maintainer. Do not represent this handoff as a completed redesign.

## Architecture progress

The fit result now lives in `models.py` and local parameter refinement in
`optimization/_refinement.py`. Existing imports are retained; `core.py` and
`criteria.py` still need substantive decomposition. `docs/architecture.md`
records current boundaries and distinguishes prospective weighted,
multidimensional and forecast-based methods from supported features. Existing
855 tests and Ruff passed after this extraction; this is not a completed redesign.

## Package directories

Operators, models, solvers, criteria, forecasting and experimental smoothness
weights now use dedicated packages. Existing imports remain compatible. Core
smoothness inversion and criteria selection remain long and need further
decomposition; diagnostics, exceptions and typing have not yet been separated.
855 tests and Ruff passed after the moves.
