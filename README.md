# trendestimation

[![DOI: v0.1.0a0](https://zenodo.org/badge/DOI/10.5281/zenodo.25036047.svg)](https://doi.org/10.5281/zenodo.25036047)

**Finite-difference penalized least-squares trend estimation in Python.**

A small scientific Python package implementing established PLS trend-smoothing methods for equally spaced observations. The implementation emphasizes reusable spectral computation, stable smoothness inversion, transparent selection criteria, and independent numerical validation.

## Scope

- Arbitrary admissible integer difference orders, `0 <= d < n`.
- Zero, fixed nonzero, and Guerrero observed-difference plug-in reference means.
- Reusable full-SVD trend smoothing, conditional effective degrees of freedom, and the exact infinite-penalty limit.
- Normalized smoothness on `[0, 1]` and Guerrero's original n-denominator index.
- CV, GCV, AICc, and BIC for a fixed numeric reference mean.
- Analytical classical-LOOCV derivatives and safeguarded derivative-guided candidate refinement.
- Gaussian marginal-likelihood selection and conditional Gaussian variance-component estimates.
- Reproducible simulations from Cortés-Toto, Guerrero, and Reyes (2017), plus optional Matplotlib plots.

- Seven fit-only numerical backends: SVD, symmetric eigendecomposition, banded Cholesky, banded LU, sparse LU, optional CHOLMOD sparse Cholesky, and preconditioned conjugate gradients (PCG).
- Explicit conditional trend extrapolation (local linear, last value, damped linear) and six visualization helpers.
- Experimental direct spectral-weight fitting in `trendestimation.smoothness_weights`, with its own validation tests.

**Not included:** forecast-optimal smoothing, rolling-origin or horizon-specific time-series cross-validation, forecast intervals, or claims of forecast-optimal extrapolation. Classical LOOCV is an in-sample smoothing criterion, not chronological forecast validation.

## Installation

The initial version is `0.1.0a0` (alpha). Install from the canonical repository:

```bash
git clone https://github.com/trendestimation/trendestimation.git
cd trendestimation
python -m pip install -e .
```

For plotting, tests, documentation, and package validation:

```bash
python -m pip install -e '.[dev,docs,plot]'
```

## Release and citation

See [RELEASING.md](RELEASING.md) for the maintainer release checklist, Zenodo archiving, PyPI Trusted Publishing and documentation deployment. The first public alpha, `v0.1.0a0`, is archived on Zenodo. Cite the exact archived version using [CITATION.cff](CITATION.cff) and its [version DOI](https://doi.org/10.5281/zenodo.25036047).

Espino-Montelongo, H. (2026). *trendestimation: Finite-Difference Penalized Least-Squares Trend Estimation* (Version 0.1.0a0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.25036047

## Quick example

```python
import numpy as np
from trendestimation import TrendSmoother, select_lambda

rng = np.random.default_rng(42)
t = np.arange(100, dtype=float)
y = 0.03 * t + np.sin(t / 12) + rng.normal(0, 0.25, t.size)

smoother = TrendSmoother(len(y), order=2)
choice = select_lambda(smoother, y, criterion='gcv', mu=0.0)
fit = smoother.fit(y, lambda_=choice.lambda_, mu=0.0)

print('lambda:', choice.lambda_)
print('normalized smoothness:', fit.smoothness)
print('conditional EDF:', fit.edf_conditional)
trend = fit.trend
```

The same criterion can be searched in normalized smoothness coordinates:

```python
choice_s = select_lambda(
    smoother, y, criterion='cv', mu=0.0, search_space='smoothness'
)
print(choice_s.smoothness, choice_s.lambda_)
```

## Reference mean and criterion semantics

Passing `mu='data'` to a fit uses the arithmetic mean of the observed order-d differences, `mean(D_d @ y)`. This is Guerrero's observed-difference plug-in. The reported EDF remains conditional on that plug-in.

The classical CV, GCV, AICc, and BIC selectors require a fixed numeric `mu`. In particular, ordinary CV is not an exact leave-one-out refit of a mean that is re-estimated after each deletion. The Gaussian MLE selector accepts `mu='data'`, but then uses a conditional plug-in likelihood rather than joint estimation of `mu` and `lambda`.

## Numerical selection

For classical CV, `method='auto'` uses a deterministic multi-start derivative-guided search and compares sampled candidates, refined stationary points, and admissible boundaries. This is a numerical search, **not a certificate of global optimality**. Use `method='grid'` to retain grid-only selection or supply an explicit candidate grid. GCV, AICc, BIC, and MLE use grid selection.

The inverse smoothness map supports Brent, safeguarded Newton, safeguarded secant, and bisection methods. The exact endpoints are `S=0 -> lambda=0` and `S=1 -> lambda=infinity`; extreme interior targets can exceed float64 representability.

## Documentation

- [Documentation website](https://trendestimation.github.io/trendestimation/) — source and preview workflow are maintained in this repository.
- [Quickstart](docs/quickstart.rst)
- [Mathematical formulation](docs/mathematics.rst)
- [Smoothness coordinate](docs/smoothness_coordinate.rst)
- [Selection and numerical optimization](docs/smoothness_optimization.rst)
- [Gaussian likelihood and variance components](docs/likelihood.rst)
- [Solver backends](docs/solver_backends.rst)
- [Conditional trend extrapolation](docs/forecasting.rst)
- [API reference](docs/api.rst)

## Development and validation

```bash
python -m pip install -e '.[dev,docs,plot]'
python -m ruff check src tests
python -m pytest -q
python -m sphinx -b html -W --keep-going docs build/site
python -m build
python -m twine check dist/*
```

CI validates tests, documentation and distributions. PyPI publication and public documentation deployment are manually approved release steps.

## Scientific references

1. Guerrero, V. M. (2007). Time series smoothing by penalized least squares. *Statistics & Probability Letters*, 77, 1225–1234. https://doi.org/10.1016/j.spl.2007.03.006
2. Cortés-Toto, D., Guerrero, V. M., and Reyes, H. J. (2017). Trend smoothness achieved by penalized least squares with the smoothing parameter chosen by optimality criteria. *Communications in Statistics – Simulation and Computation*, 46(2), 1492–1507. https://doi.org/10.1080/03610918.2015.1005236
3. Weinert, H. L. (2007). Efficient computation for Whittaker-Henderson smoothing. *Computational Statistics & Data Analysis*, 52, 959–974.

## License

MIT. See [LICENSE](LICENSE). Software citation metadata are provided in [CITATION.cff](CITATION.cff).
