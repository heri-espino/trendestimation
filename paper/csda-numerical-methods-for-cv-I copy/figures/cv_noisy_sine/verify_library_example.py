"""Execute exactly the manuscript listing; check against frozen illustration."""
from pathlib import Path
import json
import runpy
import numpy as np
import trendestimation

here = Path(__file__).resolve().parent
ns = runpy.run_path(str(here/"library_example.py"))
meta = json.loads((here/"cv_noisy_sine.json").read_text(encoding="utf-8"))
expected = [[r["smoothness"], r["penalty"], r["cv_rmse"]]
            for r in meta["stationary_points"]]
np.testing.assert_allclose(ns["rows"], expected, rtol=1e-8, atol=1e-10)
series = np.loadtxt(here/"cv_series.csv", delimiter=",", skiprows=1)
np.testing.assert_allclose(ns["y"], series[:,2], atol=1e-13)
np.testing.assert_allclose(ns["fits"][0], series[:,3], atol=1e-10)
np.testing.assert_allclose(ns["fits"][2], series[:,4], atol=1e-10)
result = dict(package_version=trendestimation.__version__,
              package_path=str(trendestimation.__file__),
              numpy_version=np.__version__, stationary_rows=ns["rows"],
              verification="library listing agrees with independent SVD renderer")
(here/"library_example_verification.json").write_text(
    json.dumps(result, indent=2)+"\n", encoding="utf-8")
print(json.dumps(result, indent=2))
