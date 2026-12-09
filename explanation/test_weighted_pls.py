"""Deterministic identity checks, not performance experiments."""
import unittest
import numpy as np
from scipy.linalg import eigh
from weighted_pls import WeightedPLS, difference_matrix


class TestWeightedPLS(unittest.TestCase):
    def test_exact_example(self):
        m = WeightedPLS(difference_matrix(3, 1), np.diag([1.,4.,1.]))
        y = np.array([1.,2.,6.])
        np.testing.assert_allclose(m.fit(y, 1, 2), np.array([13,46,103])/20)
        np.testing.assert_allclose(m.fit(y, np.inf, 2), [.5,2.5,4.5])
        self.assertAlmostEqual(m.edf(1), 1.9)
        self.assertAlmostEqual(m.smoothness(1), .55)

    def test_spectral_parity(self):
        rng = np.random.default_rng(739)
        for n in (5, 9):
            for d in (1, 2, 3):
                D = difference_matrix(n,d)
                M = rng.normal(size=(n,n))
                for W in (np.eye(n), np.diag(np.linspace(.4,3.,n)),
                          M.T @ M + np.eye(n)):
                    m = WeightedPLS(D,W)
                    y = rng.normal(size=n)
                    np.testing.assert_allclose(np.sort(m.sigma**2),
                        eigh(D.T@D, W, eigvals_only=True)[-m.r:],
                        rtol=1e-8, atol=1e-10)
                    P0 = m.hat(np.inf)
                    np.testing.assert_allclose(P0@P0,P0,atol=1e-10)
                    np.testing.assert_allclose(D@P0,0,atol=1e-10)
                    np.testing.assert_allclose(P0.T@W,W@P0,atol=1e-10)
                    for lam in (0., .001, 1., 30., np.inf):
                        H = m.hat(lam)
                        np.testing.assert_allclose(m.leverage(lam),np.diag(H),atol=1e-10)
                        self.assertAlmostEqual(np.trace(H),m.edf(lam))
                        self.assertAlmostEqual(m.edf(lam),n-m.r*m.smoothness(lam))
                        if np.isfinite(lam):
                            np.testing.assert_allclose(H,np.linalg.solve(W+lam*D.T@D,W),atol=1e-10)
                        for mu in (-.3, 0., .8):
                            fit = m.fit(y,lam,mu)
                            np.testing.assert_allclose(fit,m.direct(y,lam,mu),rtol=1e-9,atol=1e-9)
                            np.testing.assert_allclose(fit,m.fit_difference_space(y,lam,mu),rtol=1e-9,atol=1e-9)
                            res = y-fit
                            self.assertAlmostEqual(m.rss(y,lam,mu),res@W@res,places=7)
                            if np.isinf(lam):
                                np.testing.assert_allclose(D@fit,mu,atol=1e-10)
                            else:
                                np.testing.assert_allclose(W@res,lam*D.T@(D@fit-mu),atol=1e-9)
                    scaled = WeightedPLS(D, 3*W)
                    np.testing.assert_allclose(m.fit(y,2,.5),scaled.fit(y,6,.5),atol=1e-10)
                    self.assertAlmostEqual(m.smoothness(2),scaled.smoothness(6))

    def test_diagonal_loo(self):
        D = difference_matrix(6,2)
        W = np.diag([1.,2.,.5,4.,1.5,3.])
        y = np.array([0.,2.,1.,5.,3.,7.])
        lam,mu = 2.,.4
        m = WeightedPLS(D,W)
        fit = m.fit(y,lam,mu)
        loo = (y-fit)/(1-m.leverage(lam))
        for i in range(len(y)):
            Wi = W.copy()
            Wi[i,i] = 0
            refit = np.linalg.solve(Wi+lam*D.T@D,
                           Wi@y+lam*mu*D.T@np.ones(D.shape[0]))
            self.assertAlmostEqual(loo[i],y[i]-refit[i])

    def test_singular_weights_rejected(self):
        with self.assertRaises(np.linalg.LinAlgError):
            WeightedPLS(difference_matrix(3,1),np.diag([1.,0.,1.]))


if __name__ == "__main__":
    unittest.main()
