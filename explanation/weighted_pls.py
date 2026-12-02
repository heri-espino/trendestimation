"""Educational fixed-SPD weighted PLS; independent of production package."""
import numpy as np
from scipy.linalg import cholesky, solve_triangular, svd, solve
from math import comb


def difference_matrix(n, d):
    if not 1 <= d < n:
        raise ValueError("Require 1 <= d < n")
    D = np.zeros((n-d, n))
    for i in range(n-d):
        D[i, i:i+d+1] = [(-1)**(d-k)*comb(d,k) for k in range(d+1)]
    return D


class WeightedPLS:
    """Cache a reduced SVD of D C^{-1}, where W=C.T C is SPD."""
    def __init__(self, D, W):
        self.D = np.asarray(D, dtype=float)
        self.W = np.asarray(W, dtype=float)
        if self.D.ndim != 2:
            raise ValueError("D must be a matrix")
        self.r, self.n = self.D.shape
        if not 0 < self.r < self.n or self.W.shape != (self.n, self.n):
            raise ValueError("Incompatible matrix dimensions")
        if not np.all(np.isfinite(self.D)) or not np.all(np.isfinite(self.W)):
            raise ValueError("Nonfinite matrix")
        if not np.array_equal(self.W, self.W.T):
            raise ValueError("W must be symmetric")
        self.C = cholesky(self.W, lower=False)
        self.B = solve_triangular(self.C.T, self.D.T, lower=True).T
        self.U, self.sigma, self.Vt = svd(self.B, full_matrices=False)
        if np.any(self.sigma <= np.finfo(float).eps * max(self.B.shape)
                  * self.sigma[0]):
            raise ValueError("Numerically rank-deficient transformed operator")
        self.V = self.Vt.T
        self.b = self.U.T @ np.ones(self.r)
        self.F = solve_triangular(self.C, self.V)
        self.G = self.Vt @ self.C

    def weights(self, lam):
        lam = float(lam)
        if np.isnan(lam) or lam < 0:
            raise ValueError("lambda must be nonnegative")
        if lam == 0:
            return np.zeros(self.r), np.ones(self.r)
        if np.isinf(lam):
            return np.ones(self.r), np.zeros(self.r)
        t = np.log(lam) + 2*np.log(self.sigma)
        return np.exp(-np.logaddexp(0., -t)), np.exp(-np.logaddexp(0., t))

    def _data(self, y, mu):
        y = np.asarray(y, dtype=float)
        mu = float(mu)
        if y.shape != (self.n,) or not np.all(np.isfinite(y)) or not np.isfinite(mu):
            raise ValueError("Require finite y and fixed numeric mu")
        return y, mu

    def fit(self, y, lam, mu=0.):
        y, mu = self._data(y, mu)
        w, _ = self.weights(lam)
        if lam == 0:
            return y.copy()
        a = self.G @ y
        return y - self.F @ (w*a - mu*(w/self.sigma)*self.b)

    def fit_difference_space(self, y, lam, mu=0.):
        y, mu = self._data(y, mu)
        w, _ = self.weights(lam)
        if lam == 0:
            return y.copy()
        e = self.D @ y - mu
        # W^{-1}D.T U = F Sigma; g = w/sigma^2.
        # Combine them algebraically to avoid explicitly squaring sigma.
        return y - self.F @ ((w/self.sigma) * (self.U.T @ e))

    def direct(self, y, lam, mu=0.):
        y, mu = self._data(y, mu)
        self.weights(lam)
        if np.isinf(lam):
            M = solve(self.W, self.D.T, assume_a="pos")
            return y - M @ solve(self.D @ M, self.D @ y - mu, assume_a="pos")
        return solve(self.W + lam*(self.D.T @ self.D),
                     self.W @ y + lam*mu*(self.D.T @ np.ones(self.r)),
                     assume_a="pos")

    def hat(self, lam):
        w, _ = self.weights(lam)
        return np.eye(self.n) - (self.F*w) @ self.G

    def leverage(self, lam):
        w, _ = self.weights(lam)
        return 1. - (self.F * self.G.T) @ w

    def edf(self, lam):
        _, h = self.weights(lam)
        return self.n - self.r + np.sum(h)

    def smoothness(self, lam):
        return np.mean(self.weights(lam)[0])

    def rss(self, y, lam, mu=0.):
        y, mu = self._data(y, mu)
        w, _ = self.weights(lam)
        c = self.G @ y - mu*self.b/self.sigma
        return np.sum((w*c)**2)


if __name__ == "__main__":
    solver = WeightedPLS(difference_matrix(3, 1), np.diag([1., 4., 1.]))
    y = np.array([1., 2., 6.])
    print("trend:", solver.fit(y, 1., 2.))
    print("EDF:", solver.edf(1.), "smoothness:", solver.smoothness(1.))
