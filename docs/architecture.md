# Architecture and extension directions

The library implements finite-difference penalized least-squares smoothing of
one equally spaced series. The supported objective is
`||y - tau||² + lambda ||D tau - mu 1||²`. See `mathematics.rst` for its
assumptions and `api.rst` for the public API.

## Current responsibilities

- `operators.py`: construct the forward-difference matrix.
- `models.py`: the fitted-trend result data structure.
- `core.py`: reusable spectral preparation, smoothness inversion and fitting.
- `solvers.py` and `_structured_solvers.py`: alternative fit-only backends.
- `criteria.py`: in-sample selection criteria and search orchestration.
- `optimization/_refinement.py`: bounded local numerical refinement.
- `likelihood.py`: conditional Gaussian likelihood and variance components.
- `forecasting.py`: explicit conditional trend extrapolation; not forecast-optimal selection.
- Plotting, simulation examples and documentation helpers are separate from numerical modules.

These boundaries are incremental: `core.py` and `criteria.py` still contain
multiple responsibilities and need further decomposition. The internal
optimization module is not a stable public API.

## Future research, not implemented here

A weighted data-fidelity term `(y-tau).T W (y-tau)` reduces to the current
objective when `W` is the identity. A fixed precision matrix, an estimated
weight matrix, and weights in the penalty are distinct models with different
assumptions. Any implementation must explicitly define matrix dimensions,
positive-definiteness requirements, conditioning, reference handling and
validation; existing unweighted selection formulas cannot be assumed to apply.

Multivariate or multidimensional trends require explicit choices about axes,
operators, coupling between series and boundary conditions. Forecast-based
selection needs chronological forecast origins, a specified horizon and loss,
and a protocol that prevents future data leakage. It must not be confused with
in-sample leave-one-out cross-validation. None of these extensions are claimed
as implemented or scientifically validated by this architecture note.
