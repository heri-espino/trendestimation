# Changelog

All notable changes to the package are documented here. Version numbers
in the source tree are not evidence of a published PyPI release.

## [Unreleased]

- Add citation metadata and documentation for the archived initial alpha.

## [0.1.0a0] — Initial public alpha (2026-12-10 UTC)

Archived software: https://doi.org/10.5281/zenodo.25036047.

### Added
- Stable log-domain normalized and Guerrero smoothness evaluation.
- Safeguarded smoothness inversion using Brent, Newton, secant, and bisection,
  with exact scalar-spectrum inverses and explicit float64-range checks.
- Smoothness-first fitting through `fit_smoothness` and
  `TrendSmoother.fit_smoothness`.
- Analytical classical-LOOCV derivatives and derivative-guided multi-start
  refinement in penalty and normalized-smoothness coordinates.
- Conditional Gaussian marginal-likelihood selection and variance-component
  estimation, with explicit assumptions and plug-in-mean limitations.
- Independent numerical validation tests for spectral fits, criteria,
  root solvers, and variance components.
- Blue-and-white Furo documentation theme and a focused mathematical guide.
- Pull-request CI, documentation preview artifacts, and manual package
  distribution validation.

### Changed
- Shift-free positive-spectrum reconstruction reduces cancellation for
  large polynomial reference shifts and high smoothness.
- Package metadata and project links now point to the canonical upstream
  repository.

### Added in the full-library follow-up
- Seven fit-only solvers, optional CHOLMOD support, PCG preconditioners and reusable direct factors.
- Conditional trend extrapolation and six plotting functions, with no claim of forecast optimality.
- Direct spectral-weight experimental module and internal documentation helpers.
- Corresponding solver, extrapolation and spectral-weight regression tests.

### Scope
- Research manuscripts, raw benchmark campaigns, forecast-optimal selection and calibrated forecast intervals remain outside the public package.

The initial alpha incorporates the original spectral PLS smoother, classical criteria, simulation examples and plotting.
