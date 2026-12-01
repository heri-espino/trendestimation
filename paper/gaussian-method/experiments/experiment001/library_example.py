import numpy as np
from trendestimation import (
    TrendSmoother, select_lambda,
)
n, d = 64, 2
mu = 0.5 / (63*62/2)
x = np.linspace(0, 1, n)
i = np.arange(n)
truth = (
    0.2 + mu*i*(i-1)/2 + 0.5*x
    + 0.4*np.sin(2*np.pi*x)
    + 0.15*np.cos(4*np.pi*x)
)
rng = np.random.default_rng(
    np.random.SeedSequence([20261201,64,2,10])
)
y = truth + 0.30*rng.normal(
    size=(n,100)
)[:,0]
S = np.r_[np.arange(1,200)/200,
          .997,.999,.9995,.9999,
          .99999,.999999,1.]
model = TrendSmoother(n, order=d)
for method in ("mle","cv","gcv","aicc","bic"):
    choice = select_lambda(
        model, y, criterion=method, mu=mu,
        grid=S, search_space="smoothness"
    )
    fit = model.fit(
        y, lambda_=choice.lambda_, mu=mu
    ).trend
    rmse = np.sqrt(np.mean((fit-truth)**2))
    print(method, choice.smoothness,
          choice.lambda_, rmse)
