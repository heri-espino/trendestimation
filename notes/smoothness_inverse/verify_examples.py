"""Reproduce the determinant polynomials and the numerical table in main.tex."""
import numpy as np
import sympy as sp
from scipy.optimize import brentq

EXPECTED = [
    [1, 6],
    [1, 12, 20],
    [1, 18, 75, 50],
    [1, 24, 166, 328, 105],
    [1, 30, 293, 1050, 1134, 196],
]
ROOTS = np.array([
    [0.166667, 1.500000, 16.500000],
    [0.223607, 2.574773, 29.567414],
    [0.259486, 4.018764, 48.983437],
    [0.283146, 5.817152, 75.993742],
    [0.300194, 7.932640, 111.804334],
])

def main():
    lam = sp.symbols("lambda")
    targets = [0.5, 0.9, 0.99]
    for r, coeffs in enumerate(EXPECTED, 1):
        n = r + 2
        D = sp.zeros(r, n)
        for i in range(r):
            D[i, i:i+3] = sp.Matrix([[1, -2, 1]])
        B = D * D.T
        P = sp.Poly((sp.eye(r) + lam * B).det(), lam)
        assert P.all_coeffs()[::-1] == coeffs
        delta = np.linalg.eigvalsh(np.array(B, dtype=float))
        assert np.all(delta > 0)
        roots = []
        for s in targets:
            lower = s / ((1-s) * delta.mean())
            upper = s / ((1-s) * (1 / np.mean(1 / delta)))
            def residual(x):
                return np.mean(x * delta / (1 + x * delta)) - s
            root = brentq(residual, lower * 0.99, upper * 1.01)
            assert abs(residual(root)) < 1e-12
            assert lower - 1e-10 <= root <= upper + 1e-10
            roots.append(root)
        np.testing.assert_allclose(roots, ROOTS[r-1], rtol=0, atol=5.1e-7)
        print(f"n={n}, r={r}: {P.as_expr()}; roots={roots}")
    print("All five determinant polynomials and fifteen inversions verified.")

if __name__ == "__main__":
    main()
