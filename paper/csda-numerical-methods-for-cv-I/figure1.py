"""Reproduce Figure 1 from the frozen seed-32 observations, including deletion checks."""
from pathlib import Path

import numpy as np
from scipy.linalg import svd
from scipy.optimize import brentq
from scipy.special import expit

SERIES = Path(__file__).parent / "experiments/experiment005/outputs/illustration_series.csv"


def verify_refits(D, y, penalty, fit, residuals):
    """Check the spectral results with independent augmented least-squares solves."""
    n = len(y)
    d = n - len(D)
    differences = np.diff(y, n=d)
    starts = np.arange(len(D))
    scale = np.sqrt(penalty)
    for i in range(n + 1):
        # The final iteration retains all observations for the full-data fit.
        keep = np.arange(n) != i
        complete = (starts > i) | (starts + d < i)
        reference = differences[complete].mean()
        design = np.vstack((np.eye(n)[keep], scale * D))
        target = np.r_[y[keep], np.full(len(D), scale * reference)]
        trend = np.linalg.lstsq(design, target, rcond=None)[0]
        if i == n:
            np.testing.assert_allclose(fit, trend, atol=1e-10, rtol=1e-10)
        else:
            np.testing.assert_allclose(residuals[i], y[i] - trend[i], atol=1e-10, rtol=1e-10)


def profile():
    x, signal, y = np.loadtxt(SERIES, delimiter=",", skiprows=1).T
    D = np.diff(np.eye(len(y)), n=3, axis=0)
    differences = D @ y
    mu = differences.mean()
    fold_mu = np.array([differences[column == 0].mean() for column in D.T])
    U, sigma, Vt = svd(D, full_matrices=False, lapack_driver="gesvd")
    V = Vt.T
    g = U.sum(axis=0) / sigma
    z = Vt @ y
    # Each numerator uses only that deletion fold's complete stencils (Prop. 5).
    numerator = V * (z - fold_mu[:, None] * g)
    denominator = V**2

    def evaluate(t):
        w = expit(2 * np.log(sigma[:, None]) + np.atleast_1d(t))
        dw = w * (1 - w)
        a = denominator @ w
        q = (numerator @ w) / a
        dq = (numerator @ dw - q * (denominator @ dw)) / a
        return w, q, 2 * np.mean(q * dq, axis=0)

    grid = np.linspace(-15, 35, 6001)
    weights, residuals, derivative = evaluate(grid)
    roots = []
    for i in np.flatnonzero(derivative[:-1] * derivative[1:] < 0):
        t = brentq(lambda v: evaluate(v)[2][0], grid[i], grid[i + 1])
        w, q, _ = evaluate(t)
        if not 0.001 < w.mean() < 0.99999:
            continue
        fit = y - V @ (w[:, 0] * (z - mu * g))
        verify_refits(D, y, np.exp(t), fit, q[:, 0])
        roots.append(dict(type="min" if derivative[i] < 0 else "max",
                          lambda_=np.exp(t), smoothness=w.mean(), fit=fit,
                          cv_rmse=np.sqrt(np.mean(q**2)),
                          reconstruction_rmse=np.sqrt(np.mean((fit - signal)**2))))
    if [r["type"] for r in roots] != ["min", "max", "min"]:
        raise ValueError("Unexpected stationary points for the published series")
    print(f"Figure 1, mean third difference = {mu:.10g}")
    for r in roots:
        print(r["type"], *(f"{k}={r[k]:.10g}" for k in
                           ("smoothness", "lambda_", "cv_rmse", "reconstruction_rmse")))
    return x, signal, y, weights.mean(axis=0), np.sqrt(np.mean(residuals**2, axis=0)), roots


if __name__ == "__main__":
    profile()
