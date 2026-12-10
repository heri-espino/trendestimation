"""Smoke-test installed distributions in isolated virtual environments."""
from pathlib import Path
import subprocess
import sys
import tempfile
import venv

SMOKE = """
from importlib.metadata import version
import numpy as np
import trendestimation as te
from trendestimation.smoothness_weights import fit_spectral_smoothness

assert version("trendestimation") == te.__version__
y = np.sin(np.arange(40) / 8)
solver = te.TrendSmoother(len(y), order=2)
reference = solver.fit(y, lambda_=10, mu=0.1).trend
for method in ("svd", "eigh", "cholesky", "banded_lu", "sparse_lu", "pcg"):
    fit = te.fit_penalized(y, order=2, lambda_=10, mu=0.1, method=method)
    np.testing.assert_allclose(fit, reference, rtol=1e-6, atol=1e-6)
assert np.isfinite(te.select_lambda(solver, y, criterion="gcv").score)
assert fit_spectral_smoothness(solver, y, smoothness=0.8).trend.shape == y.shape
assert te.forecast_trend(y, horizon=3).forecast.shape == (3,)
print("Installed distribution:", te.__version__, te.__file__)
"""


def main():
    dist = Path("dist").resolve()
    wheel = list(dist.glob("*.whl"))
    sdist = list(dist.glob("*.tar.gz"))
    if len(wheel) != 1 or len(sdist) != 1:
        raise RuntimeError("Expected exactly one wheel and one source archive.")
    for artifact in [*wheel, *sdist]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env = root / "venv"
            venv.EnvBuilder(with_pip=True).create(env)
            python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
            subprocess.run([str(python), "-m", "pip", "install", str(artifact)],
                           cwd=root, check=True)
            subprocess.run([str(python), "-m", "pip", "check"], cwd=root, check=True)
            subprocess.run([str(python), "-I", "-c", SMOKE], cwd=root, check=True)


if __name__ == "__main__":
    main()
