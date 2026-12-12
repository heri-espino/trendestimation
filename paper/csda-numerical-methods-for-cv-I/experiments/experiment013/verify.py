"""Audit the new linear illustration against its reference and the frozen beta design."""
from pathlib import Path
import csv, hashlib, json
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
def read(p):
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    manifest = json.loads((OUT/"manifest.json").read_text())
    assert manifest["experiment"] == "Experiment013"
    assert manifest["holdout_invariance_verified"] and manifest["log_future_axis"]
    assert (manifest["n_total"],manifest["n_train"],manifest["n_future"]) == (128,89,39)
    for name, digest in manifest["hashes"].items():
        assert hashlib.sha256((OUT/name).read_bytes()).hexdigest() == digest, name
    ref = read(HERE/"reference_forecast.csv")
    got = read(OUT/"forecast.csv")
    assert len(ref) == len(got) == 12
    for a,b in zip(ref,got):
        assert (a["d"],a["criterion"],a["selection"]) == (b["d"],b["criterion"],b["selection"])
        for key in ("score","smoothness","trend_rmse","future_rmse"):
            np.testing.assert_allclose(float(a[key]),float(b[key]),rtol=5e-4,atol=1e-7,err_msg=key)
    lin = read(OUT/"forecast_series.csv")
    beta = read(HERE.parent/"experiment011"/"outputs"/"forecast_series.csv")
    assert len(lin)==len(beta)==128
    def col(rows,key):
        return np.array([float(r[key]) for r in rows])
    np.testing.assert_allclose(col(lin,"x"),col(beta,"x"),rtol=0,atol=1e-14)
    np.testing.assert_allclose(col(lin,"observation")-col(lin,"signal"),col(beta,"observation")-col(beta,"signal"),rtol=0,atol=2e-14)
    np.testing.assert_allclose(col(lin,"signal"),4*col(lin,"x"),rtol=0,atol=1e-14)
    for criterion in ("cv","gcv"):
        rr=[r for r in got if r["criterion"]==criterion]
        best=min(rr,key=lambda r:float(r["score"]))
        assert best["d"]=="2" and float(best["smoothness"])==1
        for key in ("trend_rmse","future_rmse"):
            assert min(rr,key=lambda r:float(r[key]))["d"]=="2"
        np.testing.assert_allclose(col(lin,"d2_"+criterion),col(lin,"ols"),rtol=0,atol=1e-10)
    print("Experiment013 verified: hashes, 12 reference rows, paired noise, OLS equivalence, order selection and RMSE.")

if __name__=="__main__":
    main()
