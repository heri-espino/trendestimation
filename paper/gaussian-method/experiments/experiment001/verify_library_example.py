"""Check the exact manuscript listing against the independent simulation."""
import runpy, csv, json, io, contextlib
from pathlib import Path
import numpy as np
import trendestimation
here=Path(__file__).resolve().parent
out=here.parent.parent/"results"/"experiment001"
buf=io.StringIO()
with contextlib.redirect_stdout(buf):
    ns=runpy.run_path(str(here/"library_example.py"))
series=np.loadtxt(out/"example_series.csv",delimiter=",",skiprows=1)
np.testing.assert_allclose(ns["y"],series[:,2],atol=1e-12)
np.testing.assert_allclose(ns["truth"],series[:,1],atol=1e-12)
rows={v["method"]:v for v in csv.DictReader((out/"example_selections.csv").open())}
results=[]
for line in buf.getvalue().strip().splitlines():
    name,s,lam,rmse=line.split()
    method={"mle":"REML","cv":"CV","gcv":"GCV","aicc":"AICc","bic":"BIC-grid"}[name]
    row=rows[method]
    np.testing.assert_allclose([float(s),float(lam),float(rmse)],
      [float(row["selected_s"]),float(row["selected_lambda"]),float(row["rmse"])],rtol=2e-8,atol=1e-10)
    results.append(dict(method=method,s=float(s),penalty=lam,rmse=float(rmse)))
(out/"library_verification.json").write_text(json.dumps(dict(version=trendestimation.__version__,results=results),indent=2)+"\n")
print(buf.getvalue())
