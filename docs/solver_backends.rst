Numerical solver backends
=========================

Spectral and banded methods
---------------------------

The first three full-trend reconstruction backends are:

* ``svd``: full singular-value decomposition of the difference matrix.
* ``eigh``: symmetric eigendecomposition of the dense normal-product matrix.
* ``cholesky``: directly assembled banded penalty and banded Cholesky
  factorization at each positive finite penalty.

All methods solve the same penalized least-squares objective:

.. math::

   \widehat{\tau}_{\lambda,\mu}
    =\arg\min_\tau\{\|y-\tau\|^2+
       \lambda\|D_d\tau-\mu\mathbf1\|^2\}.

Given :math:`D_d=U\Sigma V^\top`, the spectral identity is

.. math::

   Q=D_d^\top D_d=V\Sigma^\top\Sigma V^\top.

SVD and ``eigh`` yield the same solution in exact arithmetic.
Numerically, forming :math:`Q` squares the nonzero-subspace condition
number and can make very small eigenvalues difficult to recover.
The banded system :math:`I+\lambda Q` is positive definite for
finite :math:`\lambda\ge0`; direct banded Cholesky uses
:math:`O(nd)` persistent penalty storage.

Backend selection
-----------------

.. code-block:: python

   import numpy as np
   from trendestimation import PreparedPLSSolver, fit_penalized

   t = np.arange(80)
   y = np.sin(t / 8) + 0.02 * t

   a = fit_penalized(y, order=2, lambda_=30., method="svd")
   b = fit_penalized(y, order=2, lambda_=30., method="eigh")
   c = fit_penalized(y, order=2, lambda_=30., method="cholesky")
   assert np.allclose(a, b, atol=1e-7)
   assert np.allclose(a, c, atol=1e-7)

   prepared = PreparedPLSSolver(len(y), order=2, method="cholesky")
   multiple_trends = prepared.fit_many(y, [1., 10., 100.])

The convenience function returns a 1-D array. The reusable class
also returns a 1-D trend from ``.fit`` and an array of trends
from ``.fit_many``. All methods support numeric fixed ``mu`` and
``mu="data"``, :math:`\lambda=0` and
:math:`\lambda=\infty`. The spectral backends reuse the observation
projection within ``.fit_many``; Cholesky refactorizes for
each positive penalty.

**API distinction:** the original ``TrendSmoother`` and
``fit_trend`` interfaces continue to provide a structured
``FitResult``, smoothness, EDF and criterion selection based on
SVD. The alternative backend interface computes **only the fitted
trend**, without silently performing expensive spectral work.
Cholesky does not automatically yield exact LOOCV leverages or EDF.
The **fit-only default method remains** ``svd`` for numerical consistency.
Banded Cholesky is explicitly selectable for efficient direct fits;
no universal speed winner is assumed. The spectral SVD remains the default for
``TrendSmoother``, ``fit_trend``, and ``select_lambda``: exact EDF,
normalized smoothness and CV/GCV/AICc/BIC/MLE scoring require additional
diagnostics that a single banded Cholesky fit does not supply.

For an automatic fit-only backend and an explicit equivalent spectral
fit, respectively:

.. code-block:: python

   fit_auto = fit_penalized(y, lambda_=30., order=2, mu=0.15)
   fit_svd = fit_penalized(y, lambda_=30., order=2, mu=0.15,
                           method="svd")
   assert np.allclose(fit_auto, fit_svd, atol=2e-7)

These two interfaces return only the trend, not a ``FitResult``.

Computational considerations
----------------------------

For fixed small difference order, banded Cholesky uses linear storage in the series length and avoids dense spectral setup. The spectral representation supports reusable diagnostic calculations. Compare total setup and repeated-fit cost on the same workload; no universal speed ranking is claimed.

Sparse and iterative backends
------------------------------------------

Additional fit-only methods: ``banded_lu`` (general banded LAPACK),
``sparse_lu`` (SciPy SuperLU), ``sparse_cholesky`` (true CHOLMOD via
optional scikit-sparse), and ``pcg`` (matrix-free conjugate gradient).
PCG provides ``preconditioner='fft'``, ``'dst'``, ``'jacobi'``, or
``'none'``, along with numerical tolerance and maximum iteration settings.

.. code-block:: python

   import numpy as np
   from trendestimation import PreparedPLSSolver
   y = np.sin(np.arange(1000) / 8)
   y1, y2 = y, y + 0.1
   model = PreparedPLSSolver(1000, 2, method='pcg',
                             preconditioner='fft', cg_rtol=1e-9)
   fit = model.fit(y, lambda_=100., mu='data')
   print(model.cg_iterations, model.cg_relative_residual)

   reused = PreparedPLSSolver(1000, 2, method='sparse_lu',
                               factor_cache=True)
   fit1 = reused.fit(y1, lambda_=100., mu=0.)
   fit2 = reused.fit(y2, lambda_=100., mu=.15)
   print(reused.cached_factor_count)

The finite-penalty RHS is formed directly as
:math:`y+\lambda\mu D_d^\top\mathbf 1`, with no high-degree
polynomial cancellation. FFT/DST preconditioners use surrogate boundary
conditions and are NOT exact natural-boundary eigenvectors. Failed PCG
convergence raises rather than silently falling back to another method.

CHOLMOD is an optional external dependency; after installing SuiteSparse,
install the package extra with ``python -m pip install "trendestimation[cholmod]"``
when available on PyPI, or ``python -m pip install -e ".[cholmod]"`` from a clone. 
SciPy ``spsolve`` and
``splu`` do not automatically provide sparse Cholesky. Existing SVD
smoothness-index inversion, EDF, CV/GCV/AICc/BIC/MLE selection and the
full-SVD default remain unchanged. Fit-only timings cannot be used as
complete-criterion selection timings.

The solver parity and convergence tests are included in the software test suite.
See :doc:`api` for the public signatures.
