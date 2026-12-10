Gaussian marginal likelihood and variance components
====================================================

Model assumptions
-----------------

The ``mle`` criterion uses a Gaussian variance-components interpretation
of the same finite-difference PLS estimator. Write

.. math::

   y=\tau+\varepsilon,\qquad
   \varepsilon\sim N(0,\sigma_\varepsilon^2 I),

and assume centered latent order-d differences satisfy

.. math::

   D_d\tau-\mu\mathbf{1}
   \sim N(0,\sigma_\eta^2 I).

The penalty is the variance ratio

.. math::

   \lambda=\frac{\sigma_\varepsilon^2}{\sigma_\eta^2}.

This is a Gaussian distributional model, not merely a deterministic
re-expression of the PLS objective. The unpenalized polynomial
nullspace is treated as a nuisance component.

Profile likelihood
------------------

Let :math:`r=n-d`, let :math:`\delta_j>0` be the positive eigenvalues
of :math:`D_d^\top D_d`, and let :math:`z_j` be the corresponding
spectral coordinates of :math:`y-p_\mu`. The marginal variance factor is

.. math::

   c_j(\lambda)=1+\frac{1}{\lambda\delta_j}.

The profiled observation variance is

.. math::

   \widehat{\sigma}_\varepsilon^2(\lambda)
   =\frac1r\sum_{j=1}^r\frac{z_j^2}{c_j(\lambda)}.

Up to additive terms independent of :math:`\lambda`, the score minimized
by ``criterion="mle"`` is

.. math::

   L_{\mathrm{profile}}(\lambda)
   =r\log\left(
      \frac1r\sum_{j=1}^r\frac{z_j^2}{c_j(\lambda)}
     \right)
     +\sum_{j=1}^r\log c_j(\lambda).

Smaller values are preferred. The zero-penalty endpoint has an improper
latent prior and receives an infinite score. The model requires
:math:`d\ge1` and at least two positive-penalty coordinates.

Example
-------

.. code-block:: python

   import numpy as np
   from trendestimation import (
       TrendSmoother,
       select_lambda,
       estimate_variance_components,
   )

   rng = np.random.default_rng(42)
   y = np.linspace(0, 2, 40) + rng.normal(0, 0.3, 40)
   smoother = TrendSmoother(len(y), order=2)

   selected = select_lambda(smoother, y, criterion="mle", mu=0.0)
   components = estimate_variance_components(
       smoother, y, lambda_=selected.lambda_, mu=0.0
   )

   print("lambda:", selected.lambda_)
   print("observation variance:", components.observation_variance)
   print("difference variance:", components.difference_variance)

   # The variance ratio recovers the supplied finite penalty.
   assert np.isclose(
       components.observation_variance / components.difference_variance,
       selected.lambda_,
   )

Interpretation and limitations
------------------------------

The public :class:`trendestimation.likelihood.VarianceComponents` result reports
observation-noise variance and latent order-d difference variance,
together with their standard deviations. The latter is not the variance
of the full latent trend. These estimates are conditional on the supplied
penalty and reference mean; no standard errors or confidence intervals
are claimed. Observation-noise variance is not the raw residual MSE.

The option ``mu="data"`` plugs in :math:`\operatorname{mean}(D_dy)`.
This is a conditional likelihood, not joint estimation of :math:`\mu`
and :math:`\lambda`. Classical CV, GCV, AICc, and BIC continue to require
a fixed numeric :math:`\mu`.

The Gaussian marginal-likelihood derivation is distinct from the
classical squared-error selection criteria and should be interpreted
under its stated stochastic assumptions. See :doc:`mathematics` for
the common PLS formulation and :doc:`api` for callable signatures.
