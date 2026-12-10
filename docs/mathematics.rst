Mathematics and computational scope
===================================

Problem and notation
--------------------

Let :math:`y\in\mathbb{R}^n` be equally spaced observations,
:math:`0\le d<n` an integer difference order, and
:math:`D_d\in\mathbb{R}^{(n-d)\times n}` the forward-difference
operator. For a scalar reference mean :math:`\mu` and penalty
:math:`\lambda\ge0`, the estimator is

.. math::

   \widehat\tau_{\lambda,\mu}
   =\arg\min_{\tau\in\mathbb{R}^n}
   \left\{
     \|y-\tau\|_2^2+
     \lambda\|D_d\tau-\mu\mathbf{1}\|_2^2
   \right\}.

For :math:`d=2`, for example,
:math:`(D_2\tau)_t=\tau_{t+2}-2\tau_{t+1}+\tau_t`.
The package uses forward differences and equally spaced observations.

Reference shift and smoothing matrix
------------------------------------

Choose a particular vector :math:`p_\mu` satisfying
:math:`D_dp_\mu=\mu\mathbf{1}`. For :math:`d\ge1`, one
choice is :math:`(p_\mu)_t=\mu\binom{t}{d}`, with
:math:`t=0,\ldots,n-1`; for :math:`d=0`, use
:math:`p_\mu=\mu\mathbf{1}`.

For fixed numeric :math:`\mu`, the normal equations give

.. math::

   \widehat\tau_{\lambda,\mu}
   =p_\mu+H_\lambda(y-p_\mu),
   \qquad
   H_\lambda=(I+\lambda D_d^\top D_d)^{-1}.

The symmetric penalty matrix has :math:`d` zero eigenvalues and
:math:`n-d` positive eigenvalues for :math:`1\le d<n`.
A full SVD of :math:`D_d` provides the positive spectrum and the
nullspace. The implementation evaluates the infinite-penalty endpoint
as the exact nullspace projection rather than approximating it with an
arbitrarily large finite penalty.

The current implementation also forms the positive spectral coordinates
without subtracting a potentially large polynomial reference from the
observations. This shift-free reconstruction is algebraically equivalent
to the PLS solution and reduces cancellation at high difference orders
and near-unit smoothness.

Effective degrees of freedom and smoothness
-------------------------------------------

For fixed :math:`\mu`, the conditional effective degrees of freedom are

.. math::

   \operatorname{EDF}(\lambda)
   =\operatorname{tr}(H_\lambda)
   =d+\sum_{j=1}^{n-d}\frac{1}{1+\lambda\delta_j},

where :math:`\delta_j>0` are the positive eigenvalues of
:math:`D_d^\top D_d`.

The normalized trace-based smoothness index is

.. math::

   S(\lambda)
   =\frac{n-\operatorname{tr}(H_\lambda)}{n-d}
   =\frac{1}{n-d}\sum_{j=1}^{n-d}
     \frac{\lambda\delta_j}{1+\lambda\delta_j}.

It satisfies :math:`S(0)=0`, :math:`S(\infty)=1`, and is
strictly increasing. Guerrero's original index uses denominator
:math:`n` instead:

.. math::

   S_G(\lambda)
   =1-\frac{\operatorname{tr}(H_\lambda)}{n}
   =\frac{n-d}{n}S(\lambda).

Thus :math:`S_G(\infty)=(n-d)/n=1-d/n`, whereas the normalized
index has upper endpoint one. Both EDF and these trace indices are
conditional on :math:`\mu`; if :math:`\mu` is estimated from the
observations, they do not automatically include the additional
data-dependence of that estimation step.

Selection criteria
------------------

Let :math:`r=y-\widehat\tau_{\lambda,\mu}` and
:math:`h_i=(H_\lambda)_{ii}`. The classical leave-one-out identity
for a fixed linear smoother and fixed numeric :math:`\mu` is

.. math::

   \operatorname{CV}(\lambda)
   =\frac1n\sum_{i=1}^n
     \left(\frac{r_i}{1-h_i}\right)^2.

The generalized cross-validation score is

.. math::

   \operatorname{GCV}(\lambda)
   =\frac{\|r\|_2^2/n}
     {(1-\operatorname{tr}(H_\lambda)/n)^2}.

The package's AICc and BIC conventions are

.. math::

   \operatorname{AICc}(\lambda)
   =\log(\operatorname{RSS}/n)
     +\frac{2k+1}{n-k-2},

.. math::

   \operatorname{BIC}(\lambda)
   =\log(\operatorname{RSS}/n)+\frac{k\log n}{n},

where :math:`k=\operatorname{tr}(H_\lambda)` and
:math:`\operatorname{RSS}=\|r\|_2^2`. Smaller scores are preferred.
The classical selectors require a fixed numeric reference mean. In
particular, ordinary LOOCV is not chronological validation: a deleted
observation can be predicted using later observations retained in the fit.

The analytical CV derivative is evaluated from the cached spectral
representation. For :math:`H_\lambda=(I+\lambda Q)^{-1}`,
:math:`Q=D_d^\top D_d`, differentiation gives
:math:`H_\lambda'=-H_\lambda QH_\lambda`. The implementation uses
algebraically equivalent positive-spectrum formulas to avoid subtractive
cancellation near zero penalty. Its automatic multi-start search is a
numerical candidate search, not a proof of global optimality.

Gaussian marginal likelihood
----------------------------

The optional ``mle`` criterion assumes Gaussian observation noise and
Gaussian latent differences. On the :math:`r=n-d` positive-penalty
spectral coordinates :math:`z_j`, let :math:`\delta_j>0` be the
penalty eigenvalues and define

.. math::

   c_j(\lambda)=1+\frac{1}{\lambda\delta_j}.

After profiling the observation variance, the implementation minimizes
the negative marginal log-likelihood up to terms independent of
:math:`\lambda`:

.. math::

   L_{\mathrm{profile}}(\lambda)
   =r\log\left[
      \frac1r\sum_{j=1}^r\frac{z_j^2}{c_j(\lambda)}
     \right]
     +\sum_{j=1}^r\log c_j(\lambda).

The corresponding variance ratio is
:math:`\lambda=\sigma_\varepsilon^2/\sigma_\eta^2`, where
:math:`\sigma_\varepsilon^2` is observation-noise variance and
:math:`\sigma_\eta^2` is the variance of centered latent order-d
differences. The polynomial nullspace is treated as an unpenalized
nuisance component. This Gaussian likelihood is an additional
distributional assumption; it should not be attributed to the
second-moment variance-ratio interpretation alone.

If ``mu="data"``, the observed-difference mean is plugged in before
the likelihood is evaluated. The resulting score is conditional on
that plug-in and is not joint maximum likelihood over
:math:`(\lambda,\mu)`. See :doc:`likelihood`.

Computational considerations and limitations
----------------------------------------------

A reusable full SVD requires :math:`O(n^3)` preprocessing time and
:math:`O(n^2)` memory. After projection, spectral summaries and
GCV/AICc/BIC candidate scores require :math:`O(n)` operations;
exact CV leverage and residual calculations and a reconstructed
fitted trend require :math:`O(n^2)` operations.

High difference orders can be numerically ill-conditioned.
The data are assumed equally spaced, the objective is unweighted,
and no universal runtime advantage over specialized banded methods
is claimed. The package implements in-sample trend smoothing and
does not provide forecast-optimal tuning, rolling-origin validation,
or calibrated forecast intervals.

References
----------

- Guerrero, V. M. (2007). Time series smoothing by penalized least squares.
  *Statistics & Probability Letters*, 77, 1225–1234.
  https://doi.org/10.1016/j.spl.2007.03.006
- Cortés-Toto, D., Guerrero, V. M., and Reyes, H. J. (2017).
  Trend smoothness achieved by penalized least squares with the smoothing
  parameter chosen by optimality criteria. *Communications in Statistics –
  Simulation and Computation*, 46(2), 1492–1507.
  https://doi.org/10.1080/03610918.2015.1005236
- Weinert, H. L. (2007). Efficient computation for Whittaker-Henderson
  smoothing. *Computational Statistics & Data Analysis*, 52, 959–974.
