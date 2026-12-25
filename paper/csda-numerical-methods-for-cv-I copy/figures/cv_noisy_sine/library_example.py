import numpy as np
from scipy.optimize import brentq
from trendestimation import (
    TrendSmoother, score_lambda
)
from trendestimation.criteria import cv_derivative

rng = np.random.default_rng(32)
x = np.linspace(0, 2*np.pi, 64)
y = np.sin(x) + 0.4*rng.normal(size=x.size)
model = TrendSmoother(len(y), order=3)
brackets = [(-4, -2), (0, .1), (9, 11)]
rows, fits = [], []
for a, b in brackets:
    t = brentq(
        lambda t: np.exp(t)*cv_derivative(
            model, y, lambda_=np.exp(t), mu=0.
        ), a, b
    )
    lam = np.exp(t)
    s = model.smoothness(lam)
    rmse = np.sqrt(score_lambda(
        model, y, lambda_=lam,
        criterion="cv", mu=0.
    ))
    rows.append((s, lam, rmse))
    fits.append(model.fit(
        y, lambda_=lam, mu=0.
    ).trend)

print(np.asarray(rows))
