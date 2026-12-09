"""Optional local CV refinements, with deterministic nonconvex regression cases."""
import numpy as np
import pytest
from numpy.testing import assert_allclose

from trendestimation import TrendSmoother, score_lambda, select_lambda
from trendestimation.criteria import (
    _cv_log_curvature, _cv_score_and_log_derivative, _cv_smoothness_curvature,
    _refine_root,
)

METHODS = ["brentq", "newton", "secant", "bisect", "bisection", "lbfgsb"]


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("space", ["lambda", "smoothness"])
def test_multimodal_cv_refinement(method, space):
    n = 64
    y = np.sin(np.linspace(0, 2*np.pi, n)) + 0.4*np.random.default_rng(32).normal(size=n)
    solver = TrendSmoother(n, 3)
    result = select_lambda(solver, y, criterion="cv", method=method, search_space=space)
    # The published second detected minimum has RMSE approximately 0.424042.
    assert np.sqrt(result.score) == pytest.approx(0.424042, abs=3e-6)
    assert result.smoothness == pytest.approx(0.960228, abs=2e-4)
    assert_allclose(result.scores, [
        score_lambda(solver, y, criterion="cv", lambda_=lam) for lam in result.grid
    ], rtol=1e-12, atol=1e-12)
    assert result.score == np.min(result.scores)
    assert result.grid[0] == 0 and np.isinf(result.grid[-1])
    assert np.isinf(result.scores[0])  # actual unregularized deletion is undefined


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("space", ["lambda", "smoothness"])
def test_nonzero_reference_and_flat_cv(method, space):
    y = np.random.default_rng(31).normal(size=13)
    solver = TrendSmoother(13, 2)
    result = select_lambda(solver, y, criterion="cv", mu=0.25, method=method,
                           search_space=space)
    baseline = select_lambda(solver, y, criterion="cv", mu=0.25, search_space=space)
    assert result.score <= baseline.score + 1e-7
    flat = select_lambda(TrendSmoother(13, 0), y, criterion="cv", mu=0.25,
                         method=method, search_space=space)
    assert flat.score == pytest.approx(np.mean((y - 0.25)**2))


@pytest.mark.parametrize("lam", [0.0001, 0.03, 1.0, 50.0, 1e4])
def test_log_and_s_curvature_against_derivative_differences(lam):
    solver = TrendSmoother(19, 3)
    y = np.random.default_rng(391).normal(size=19)
    coord = solver._prepare(y, 0.13)[-1]
    h = 1e-4
    def grad(t):
        return _cv_score_and_log_derivative(solver, coord, np.exp(t))[1]
    t = np.log(lam)
    expected = (grad(t+h) - grad(t-h))/(2*h)
    assert_allclose(_cv_log_curvature(solver, coord, lam), expected, rtol=2e-5, atol=1e-8)
    s = solver.smoothness(lam)
    step = min(s, 1-s)*1e-4
    def grad_s(x):
        penalty = solver.lambda_for_smoothness(x)
        return grad(np.log(penalty))/solver._smoothness_log_derivative(np.log(penalty))
    actual = _cv_smoothness_curvature(solver, coord, lam, grad(t))
    assert_allclose(actual, (grad_s(s+step)-grad_s(s-step))/(2*step),
                    rtol=3e-5, atol=1e-6)


@pytest.mark.parametrize("method", ["newton", "secant", "bisect", "brentq"])
def test_root_solver_bracket_and_convergence(method):
    def f(x):
        assert 0 <= x <= 2
        return x*x - 2
    root = _refine_root(f, lambda x: 2*x, 0., 2., method, tol=1e-12, maxiter=100)
    assert root == pytest.approx(np.sqrt(2), abs=2e-12)


def test_invalid_refinement_combinations():
    solver = TrendSmoother(8, 2)
    y = np.arange(8.)
    for method in METHODS:
        with pytest.raises(ValueError, match="only supported"):
            select_lambda(solver, y, criterion="gcv", method=method)
        with pytest.raises(ValueError, match="not both"):
            select_lambda(solver, y, criterion="cv", method=method, grid=[1.0])
