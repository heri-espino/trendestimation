"""Published finite-difference penalized least-squares trend estimation."""

from .core import (
    FitResult,
    TrendSmoother,
    difference_matrix,
    fit_smoothness,
    fit_trend,
)
from .criteria import (
    SelectionResult,
    cv_derivative,
    score_lambda,
    select_lambda,
)
from .examples import SimulatedSeries, simulate_cortes_toto
from .likelihood import VarianceComponents, estimate_variance_components
from .plotting import plot_selection, plot_trend

__all__ = [
    "FitResult",
    "TrendSmoother",
    "difference_matrix",
    "fit_trend",
    "fit_smoothness",
    "SelectionResult",
    "cv_derivative",
    "score_lambda",
    "select_lambda",
    "VarianceComponents",
    "estimate_variance_components",
    "SimulatedSeries",
    "simulate_cortes_toto",
    "plot_selection",
    "plot_trend",
]

__version__ = "0.1.0a0"
