Getting started
===============

Installation
------------

The initial version is an alpha release candidate. Once published to PyPI,
install the exact alpha with:

.. code-block:: console

   python -m pip install trendestimation==0.1.0a0

Alternatively, from a local clone of the canonical repository, install the
package in editable mode:

.. code-block:: console

   python -m pip install -e .

For optional plots, tests, and documentation:

.. code-block:: console

   python -m pip install -e ".[dev,docs,plot]"

Your first trend
----------------

The package estimates an in-sample trend by minimizing

.. math::

   \|y-\tau\|_2^2+
   \lambda\|D_d\tau-\mu\mathbf{1}\|_2^2.

A reusable :class:`trendestimation.core.TrendSmoother` constructs the spectral
factorization once and reuses it across penalties.

.. code-block:: python

   import numpy as np
   from trendestimation import TrendSmoother, select_lambda

   rng = np.random.default_rng(42)
   t = np.arange(100, dtype=float)
   y = 0.03 * t + np.sin(t / 12) + rng.normal(0, 0.25, t.size)

   smoother = TrendSmoother(len(y), order=2)
   choice = select_lambda(smoother, y, criterion="gcv", mu=0.0)
   fit = smoother.fit(y, lambda_=choice.lambda_, mu=0.0)

   print("Selected penalty:", choice.lambda_)
   print("Normalized smoothness:", fit.smoothness)
   print("Conditional EDF:", fit.edf_conditional)
   trend = fit.trend

Choose a smoothness level directly
-----------------------------------

The normalized index :math:`S\in[0,1]` is a one-to-one reparameterization
of the penalty for fixed sample length and difference order.

.. code-block:: python

   from trendestimation import fit_smoothness

   fit = fit_smoothness(y, smoothness=0.8, order=2, mu=0.0)
   print(fit.lambda_, fit.smoothness)

For repeated fits, reuse the same smoother:

.. code-block:: python

   fit = smoother.fit_smoothness(y, smoothness=0.8, mu=0.0)

See :doc:`smoothness_coordinate` for the trace interpretation and
:doc:`smoothness_optimization` for numerical inversion and search methods.

Classical selection criteria
----------------------------

The supported classical criteria are ``cv``, ``gcv``, ``aicc``, and ``bic``.
They use a **fixed numeric reference mean**. For classical CV, the default
``method="auto"`` uses derivative-guided candidate refinement; use
``method="grid"`` or supply ``grid=`` for grid-only selection.

.. code-block:: python

   cv = select_lambda(
       smoother, y, criterion="cv", mu=0.0, method="auto"
   )
   grid_cv = select_lambda(
       smoother, y, criterion="cv", mu=0.0, method="grid"
   )

The automatic search compares sampled candidates, refined stationary points,
and boundary limits. It is not a certificate of global optimality.

Reference means
---------------

Passing ``mu="data"`` to a fit uses the arithmetic mean of the observed
order-d differences, :math:`\operatorname{mean}(D_dy)`. This is the
observed-difference plug-in described by Guerrero (2007).

.. code-block:: python

   fit_data_mean = smoother.fit(y, lambda_=20.0, mu="data")
   print("Observed-difference reference mean:", fit_data_mean.mu)

The classical CV/GCV/AICc/BIC selectors do not accept ``mu="data"``:
ordinary LOOCV would need to re-estimate that data-dependent mean in every
deletion refit. The reported EDF also remains conditional on the supplied
or plug-in reference mean.

Gaussian marginal likelihood
----------------------------

The optional Gaussian marginal-likelihood criterion is ``mle``. It profiles
the observation variance and treats the polynomial nullspace as an
unpenalized nuisance component.

.. code-block:: python

   from trendestimation import estimate_variance_components

   mle = select_lambda(smoother, y, criterion="mle", mu="data")
   components = estimate_variance_components(
       smoother, y, lambda_=mle.lambda_, mu="data"
   )
   print(components.observation_variance)
   print(components.difference_variance)

With ``mu="data"``, this is a conditional plug-in likelihood, not joint
maximum likelihood over the reference mean and penalty. See
:doc:`likelihood` for the assumptions and interpretation.

Plots
-----

Matplotlib is optional and is imported only when plotting functions are
called.

.. code-block:: python

   from trendestimation import plot_trend, plot_selection

   ax = plot_trend(y, fit)
   ax = plot_selection(cv)

Next steps
----------

- :doc:`mathematics` — estimator, spectral representation, criteria, and assumptions.
- :doc:`smoothness_coordinate` — normalized smoothness and effective degrees of freedom.
- :doc:`smoothness_optimization` — CV derivatives and safeguarded root solvers.
- :doc:`likelihood` — Gaussian marginal likelihood and variance components.
- :doc:`solver_backends` — seven alternative fit-only numerical methods.
- :doc:`forecasting` — conditional trend extrapolation.
- :doc:`api` — public Python API.
