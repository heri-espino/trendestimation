# Agent instructions — trendestimation

This repository is the canonical, public Python package for published
finite-difference penalized least-squares trend smoothing.

## Scope boundary

- Maintain the production package under `src/trendestimation/`.
- Keep the complete Python library, including fit-only solver backends, explicit conditional extrapolation, plotting, and documented experimental modules.
- Do not add forecast-optimal smoothing, rolling-origin/TSCV methods,
  calibrated forecast intervals, NGSIM research applications, manuscripts, or benchmark campaigns without separate scientific review and maintainer approval. Existing numerical backends and conditional extrapolation are included; research modules must retain explicit experimental labels.
- Preserve the distinction between fixed numeric `mu` and the
  observed-difference plug-in `mu="data"`.
- Do not describe ordinary LOOCV as chronological forecast validation.
- Do not claim that finite derivative-guided scans certify global optimality.

## Repository-first workflow

Before editing, inspect `README.md`, this file, `SMCCA_REFOCUS.md`,
`pyproject.toml`, all source modules, tests, documentation, and workflows.
Preserve existing API conventions and mathematical assumptions. Work on
a topic branch; do not push directly to `main`.

## Scientific and numerical contracts

- The objective is `||y-tau||^2 + lambda ||D_d tau - mu*1||^2`.
- For fixed `mu`, `H_lambda = (I + lambda D_d.T D_d)^(-1)`.
- The full SVD is the package's current reusable spectral implementation.
- Preserve the exact `lambda=0` and `lambda=infinity` limits.
- Normalized smoothness is `(n - tr(H))/(n-d)`; Guerrero's original
  index uses denominator `n`.
- Report EDF as conditional on the supplied reference mean.
- Classical CV/GCV/AICc/BIC require fixed numeric `mu`.
- Gaussian MLE is conditional on its stated Gaussian assumptions; when
  `mu="data"` it is a plug-in likelihood, not joint estimation.
- Numerical changes require independent reference tests, including
  nonzero `mu`, boundary penalties, and high difference orders.

## Validation

    python -m pip install -e ".[dev,docs,plot]"
    python -m ruff check src tests
    python -m pytest -q
    python -m sphinx -n -W --keep-going -b html docs build/site
    python -m build
    python -m twine check dist/*

Do not invent benchmark results. Keep timing studies separate from
correctness tests and document machine/software provenance for any
published performance claim.

## Release controls

The package version remains a pre-release candidate until maintainers
approve a release. Package publication and public documentation deployment
are separate, manually approved steps. Never publish to PyPI, deploy
GitHub Pages, create a release tag, or change the release version without
explicit maintainer authorization.
