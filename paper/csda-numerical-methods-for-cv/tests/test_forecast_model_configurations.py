"""Small deterministic checks for d, nonzero reference means and diagonal W."""
import unittest
import numpy as np
from figures.forecast_model_sensitivity.render import (
    prepare_spectral, lambda_from_s, fit_at_s, forecast_continuation,
)

class ForecastModelConfigurationTests(unittest.TestCase):
    def test_weighted_fits_deletion_and_continuation(self):
        n, horizon = 18, 5
        t = np.arange(1, n+1)
        y = np.sin(t/3) + .01*t
        for d in (1, 2, 3):
            for omega in (np.ones(n), np.linspace(.6, 1.4, n)):
                mu = .02/(d+1)
                model = prepare_spectral(y, d, omega, mu)
                s = .63
                lam = lambda_from_s(model["rho"], s)
                w = lam*model["rho"]/(1+lam*model["rho"])
                _, _, tau = fit_at_s(model, s)
                Q = model["D"].T@model["D"]
                rhs = omega*y + lam*mu*model["D"].T@np.ones(n-d)
                direct = np.linalg.solve(np.diag(omega)+lam*Q, rhs)
                np.testing.assert_allclose(tau, direct, rtol=2e-9, atol=2e-9)

                e = model["V"]@(w*model["z"])
                complement = model["B"]@w
                for i in range(n):
                    omega_del = omega.copy()
                    omega_del[i] = 0
                    rhs_del = omega_del*y + lam*mu*model["D"].T@np.ones(n-d)
                    deleted = np.linalg.solve(np.diag(omega_del)+lam*Q, rhs_del)
                    np.testing.assert_allclose(
                        model["p"][i]*(y[i]-deleted[i]),
                        e[i]/complement[i], rtol=2e-8, atol=2e-8)

                fc = forecast_continuation(tau, d, mu, horizon)
                Dext = np.diff(np.eye(n+horizon), n=d, axis=0)
                omega_ext = np.r_[omega, np.zeros(horizon)]
                rhs_ext = np.r_[omega*y, np.zeros(horizon)] + (
                    lam*mu*Dext.T@np.ones(n+horizon-d))
                extended = np.linalg.solve(
                    np.diag(omega_ext)+lam*(Dext.T@Dext), rhs_ext)
                np.testing.assert_allclose(
                    extended, np.r_[tau,fc], rtol=3e-7, atol=3e-7)
                np.testing.assert_allclose((Dext@np.r_[tau,fc])[-horizon:],
                                           mu, atol=2e-10)

if __name__ == "__main__":
    unittest.main()
