API reference
=============

The public API is grouped by estimation, parameter selection, likelihood,
simulation, and visualization. Signatures and docstrings are generated
from the Python source.

Core estimation
---------------

.. automodule:: trendestimation.core
   :members: FitResult, TrendSmoother, difference_matrix, fit_trend, fit_smoothness

Selection criteria
------------------

.. automodule:: trendestimation.criteria
   :members: SelectionResult, cv_derivative, score_lambda, select_lambda

Gaussian likelihood
-------------------

.. automodule:: trendestimation.likelihood
   :members: VarianceComponents, estimate_variance_components

Published simulation examples
-----------------------------

.. automodule:: trendestimation.examples
   :members: SimulatedSeries, simulate_cortes_toto

Visualization
-------------

.. automodule:: trendestimation.plotting
   :members: plot_trend, plot_selection


Fit-only numerical backends
---------------------------

.. automodule:: trendestimation.solvers
   :members: PreparedPLSSolver, fit_penalized

Conditional trend extrapolation
-------------------------------

.. automodule:: trendestimation.forecasting
   :members: TrendForecast, forecast_trend

.. automodule:: trendestimation.forecast_plots
   :members: plot_forecast, plot_forecast_dashboard, plot_forecast_methods, plot_residual_diagnostics, plot_smoothness_comparison, plot_smoothness_path

Experimental direct spectral weights
------------------------------------

This separate module is included for reproducibility; its interface is experimental.

.. automodule:: trendestimation.smoothness_weights
   :members: SpectralSmoothnessFit, fit_spectral_smoothness
