"""Independent verification of the finite-difference forecasting continuation."""
from math import comb
import unittest
import numpy as np


class ForecastContinuation(unittest.TestCase):
    def test_weighted_extended_normal_equations(self):
        for n in (8, 12):
            for d in (1, 2, 3, 4):
                D = np.diff(np.eye(n), n=d, axis=0)
                w = np.linspace(.5, 2, n)
                y = np.sin(np.arange(n)*.2)
                P = np.sqrt(w)
                L = D/P
                _, sigma, Vt = np.linalg.svd(L, full_matrices=False)
                rho = sigma**2
                b = (Vt@(L.T@np.ones(n-d)))/rho
                for h in (1, 4, 8):
                    Dt = np.diff(np.eye(n+h), n=d, axis=0)
                    Wt = np.diag(np.r_[w, np.zeros(h)])
                    a = np.zeros(n)
                    for k in range(d):
                        for l in range(k+1):
                            a[-1-l] += comb(h+k-1,k)*(-1)**l*comb(k,l)
                    for mu in (0., .25):
                        z = Vt@(P*y)-mu*b
                        for lam in (.05, 2., 50.):
                            with self.subTest(n=n,d=d,h=h,mu=mu,lam=lam):
                                q = lam*rho/(1+lam*rho)
                                tau = y-(Vt.T@(q*z))/P
                                rhs = (np.r_[w*y,np.zeros(h)]
                                    +lam*mu*Dt.T@np.ones(n+h-d))
                                ext = np.linalg.solve(Wt+lam*Dt.T@Dt,rhs)
                                forecast = (a@y
                                    -(a/P)@Vt.T@(q*z)
                                    +mu*comb(h+d-1,d))
                                np.testing.assert_allclose(
                                    ext[:n],tau,rtol=1e-7,atol=1e-7)
                                np.testing.assert_allclose(
                                    ext[-1],forecast,rtol=1e-7,atol=1e-7)
                                np.testing.assert_allclose(
                                    (Dt@ext)[-h:],mu,rtol=1e-7,atol=1e-7)


if __name__ == "__main__":
    unittest.main()
