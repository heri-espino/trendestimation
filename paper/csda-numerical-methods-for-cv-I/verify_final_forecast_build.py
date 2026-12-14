"""Verify the variance identity, reproduce Experiment016 without altering its archives,
and audit the revised manuscript PDF. Run from any directory."""
import argparse, csv, json, re, subprocess, sys, tempfile
from pathlib import Path
from math import comb
import numpy as np

ROOT = Path(__file__).resolve().parent
EXP = ROOT / "experiments" / "experiment016"
def reproduce():
    sys.path.insert(0, str(EXP))
    import run as exp
    for n in (12, 32, 89):
        for d in range(1, min(6, n//2)+1):
            D = np.diff(np.eye(n), n=d, axis=0)
            np.testing.assert_equal(np.sum(D.sum(axis=0)**2), 2*comb(2*d-2,d-1))
    ref = EXP / "outputs" / "forecast.csv"
    with tempfile.TemporaryDirectory() as tmp:
        exp.OUT = Path(tmp)
        exp.main()
        with ref.open(newline="",encoding="utf-8") as f:
            original = list(csv.DictReader(f))
        with (exp.OUT/"forecast.csv").open(newline="",encoding="utf-8") as f:
            actual = list(csv.DictReader(f))
        key = lambda r: (r["signal"], int(r["d"]), r["criterion"])
        assert len(original)==len(actual)==36
        for a,b in zip(sorted(original,key=key),sorted(actual,key=key)):
            assert key(a)==key(b)
            for name in ("mu","score","s","lambda_","history_rmse","future_rmse"):
                # Different BLAS builds can change the last digits of the local scalar refinement.
                np.testing.assert_allclose(float(a[name]),float(b[name]),
                    rtol=2e-4 if name=="lambda_" else 2e-5,atol=2e-7,err_msg=str((key(a),name)))
        for sig in ("linear","beta"):
            for criterion in ("cv","gcv","sure"):
                win=lambda rr:min((r for r in rr if r["signal"]==sig and r["criterion"]==criterion),
                                  key=lambda r:float(r["score"]))
                assert key(win(original))==key(win(actual))
        out=ROOT/"provenance"/"data-reference-review"
        out.mkdir(parents=True,exist_ok=True)
        (out/"forecast-reproduced.csv").write_bytes((exp.OUT/"forecast.csv").read_bytes())
        (out/"numerical-audit.json").write_text(json.dumps({"selection_rows":36,"dense_cases":18,
            "explicit_deletion_refits":324,"variance_identity_cases":18,"selected_orders_verified":True},indent=2)+"\n")
    print("Experiment016 reproduced; variance identity and selected orders verified.",flush=True)

def audit_pdf():
    text=subprocess.check_output(["pdftotext","-layout","-enc","UTF-8",str(ROOT/"main.pdf"),"-"]).decode("utf-8")
    pages=[p for p in text.split("\f") if p.strip()]
    def locate(pattern):
        hits=[i+1 for i,p in enumerate(pages) if re.search(pattern,p,re.I|re.M)]
        assert len(hits)==1,(pattern,hits)
        return hits[0]
    for i,page in enumerate(pages,1):
        assert re.search(r"Page\s+"+str(i)+r"\s+of\s+"+str(len(pages))+r"\b",page),(i,len(pages))
    pos={f"figure{i}":locate(r"^\s*Figure\s+"+str(i)+r":") for i in range(1,5)}
    pos.update({f"table{i}":locate(r"^\s*Table\s+"+str(i)+r"\s*$") for i in range(1,4)})
    pos["table4"]=locate(r"\bTable\s+4\b")
    pos["warning"]=locate(r"warrants\s+caution")
    assert "Linear trend and degree-matched continuation" not in text
    assert not re.search(r"^\s*Figure\s+5:",text,re.M)
    assert "matched quadratic extension" not in text
    assert "degenerate baseline" not in text
    assert pos["figure3"]<=pos["figure4"]
    assert "reference-consistent continuation" in text.lower()
    assert not re.search(r"^\s*Table\s+5\s*$",text,re.M)
    assert pos["figure1"]<=pos["figure2"]<=pos["figure3"]
    assert pos["table1"]<=pos["table2"]<=pos["table3"]<=pos["table4"]
    result={"pages":len(pages),"page_numbers_verified":True,"positions":pos}
    out=ROOT/"provenance"/"data-reference-review"
    out.mkdir(parents=True,exist_ok=True)
    (out/"layout-audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--pdf",action="store_true")
    args=parser.parse_args()
    if args.pdf:audit_pdf()
    else:reproduce()
