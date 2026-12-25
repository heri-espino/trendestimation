"""Reuse the prior presentation design, with fresh inputs and status-safe summaries."""
import csv, hashlib, json, math, sys, platform
from pathlib import Path
from collections import Counter
import numpy as np
HERE=Path(__file__).resolve().parent; DATA=HERE/"outputs"; OUT=HERE/"presentation"
sys.path.insert(0,str(HERE.parent/"experiment015"))
import render as prior
import render_dashboards as dashboards
from render_compact import group,med,elapsed,status,NS,MS,METHODS,LABELS
C=("cv","gcv","sure")
def main():
    man=json.loads((DATA/"manifest.json").read_text())
    for name,h in man["hashes"].items():assert hashlib.sha256((DATA/name).read_bytes()).hexdigest()==h,name
    with (DATA/"raw_timings.csv").open(newline="") as f:allrows=list(csv.DictReader(f))
    rows=[r for r in allrows if r["protocol"]=="strict"]
    assert len(rows)==450 and len(allrows)==540
    assert len({(r["n"],r["M"],r["seed"],r["criterion"],r["method"],r["protocol"]) for r in allrows})==540
    OUT.mkdir(exist_ok=False);prior.OUT=OUT
    wins=[]
    for c in C:wins.extend(prior.table(rows,c))
    (OUT/"winners.json").write_text(json.dumps(wins,indent=2))
    # Reuse exact dashboard geometry, permitting multiple status groups per cell.
    import inspect
    src=inspect.getsource(dashboards.main)
    start=src.index("    OUT.mkdir(exist_ok=True)")
    stop=src.index("    assert len(records)==300")
    fn="def draw(rows):\n"+src[start:stop]+ "    return records,scales\n"
    scope=dict(vars(dashboards));scope["OUT"]=OUT
    exec(fn,scope);records,scales=scope["draw"](rows)
    assert len({(r["metric"],r["M"],r["criterion"],r["method"],r["status"],r["n"]) for r in records})==len(records)
    (OUT/"plotted_values.json").write_text(json.dumps(records,indent=2))
    parts=[]
    ratios=[]
    for M in MS:
        for c in C:
            q=[r for r in rows if int(r["M"])==M and r["criterion"]==c]
            rel=[r for r in allrows if int(r["M"])==M and r["criterion"]==c and r["protocol"]=="relaxed"]
            count=", ".join(f"{label} {sum(r['status']=='ok' for r in q if r['method']==m)}/15" for m,label in zip(METHODS,LABELS))
            parts.append(f"For $M={M}$, {c.upper()} validates {count}; relaxed Banded validates {sum(r['status']=='ok' for r in rel)}/15.")
            a=group(rows,M,512,c,"Right");b=group(rows,M,512,c,"Naive")
            if all(status(r)=="valid" for r in a+b):
                ratio=elapsed(b)/elapsed(a);ratios.append(ratio)
                parts.append(f"At $n=512$, $M={M}$, the {c.upper()} dense/right-only median elapsed-time ratio is {ratio:.2f}.")
    (OUT/"findings.tex").write_text(" ".join(parts)+"\n",encoding="utf-8")
    (OUT/"abstract_result.tex").write_text(
        f"At sample size 512, validated dense-inversion/right-only median elapsed-time ratios range from {min(ratios):.1f} to {max(ratios):.1f}." if len(ratios)==6 else "The matched workloads distinguish validated searches from numerical terminations.",encoding="utf-8")
    (OUT/"environment.tex").write_text(f"The runs use Windows, Python {platform.python_version()}, NumPy {np.__version__} and one BLAS thread.",encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps(dict(source=man["source_commit"],axes=scales,records=len(records),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.is_file()}),indent=2))
    print(Counter(r["status"] for r in rows),flush=True)
if __name__=="__main__":main()
