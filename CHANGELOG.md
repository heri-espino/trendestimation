# Changelog

All notable changes to the package are documented here. Version numbers
in the source tree are not evidence of a published PyPI release.

## [Unreleased]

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

### Scope
- No forecasting extensions, research manuscripts, or experimental
  solver backends are included in the package contribution.

## [0.1.0a0] — pre-release candidate

- Initial spectral finite-difference PLS smoother, classical CV/GCV/AICc/BIC,
  published simulation examples, and optional plotting.
- This version has not been published to PyPI.
