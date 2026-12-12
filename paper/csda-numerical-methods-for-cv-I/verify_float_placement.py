"""Compile-only layout audit: frozen outputs, caption pages and correct footers."""
import argparse, hashlib, json, re, subprocess
from pathlib import Path
def verify_frozen(root):
    for rel in ("experiment012/publication", "experiment013/outputs", "experiment014/outputs"):
        folder=root/"experiments"/rel
        manifest=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
        for name, expected in manifest["hashes"].items():
            f=folder/name
            actual=hashlib.sha256(f.read_bytes()).hexdigest()
            if actual!=expected:
                # Git may convert text files to CRLF on checkout.
                actual=hashlib.sha256(f.read_bytes().replace(b"\r\n",b"\n")).hexdigest()
            assert actual==expected, str(f)
    print("Frozen Experiment012/013/014 manifests verified.")
def audit(pdf):
    text=subprocess.check_output(["pdftotext","-layout","-enc","UTF-8",str(pdf),"-"]).decode("utf-8")
    pages=[p for p in text.split("\f") if p.strip()]
    def locate(pattern):
        hits=[i+1 for i,p in enumerate(pages) if re.search(pattern,p,re.M)]
        assert len(hits)==1,(pattern,hits)
        return hits[0]
    n=len(pages)
    for i,page in enumerate(pages,1):
        assert re.search(r"Page\s+"+str(i)+r"\s+of\s+"+str(n)+r"\b",page),(i,n)
    pos={f"figure{i}":locate(r"^\s*Figure\s+"+str(i)+r":") for i in range(1,5)}
    pos.update({f"table{i}":locate(r"^\s*Table\s+"+str(i)+r"\s*$") for i in range(1,2)})
    pos["benchmark"]=locate(r"5\.2\.\s+Computational performance")
    pos["illustration"]=locate(r"5\.\s+Numerical experiments")
    pos["linear"]=locate(r"5\.3\.\s+Difference order")
    pos["discussion"]=locate(r"6\.\s+Discussion and conclusions")
    pos["references"]=locate(r"\bReferences\b")
    print(json.dumps({"pages":n,"positions":pos},indent=2),flush=True)
    assert not re.search(r"^\s*Figure\s+5:",text,re.M)
    assert not re.search(r"^\s*Table\s+2\s*$",text,re.M)
    assert "Median elapsed inverse-map time excluding" not in text
    assert pos["illustration"]<=pos["benchmark"]<=pos["linear"]<=pos["discussion"]
    assert pos["illustration"]<=pos["figure1"]<=pos["figure2"]<=pos["figure3"]<=pos["figure4"]<=pos["discussion"]
    assert pos["benchmark"]<=pos["table1"]<=pos["linear"]
    assert pos["table1"]<=pos["figure3"]
    assert pos["benchmark"]<=pos["figure2"]<=pos["linear"]
    assert pos["benchmark"]<=pos["figure3"]<=pos["linear"]
    assert pos["linear"]<=pos["figure4"]<=pos["discussion"]
    assert pos["figure4"]<pos["references"]
    assert abs(pos["table1"]-pos["figure2"])<=2
    assert pos["figure1"]-pos["illustration"]<=2
    assert pos["figure2"]-pos["benchmark"]<=3
    assert pos["figure3"]-pos["benchmark"]<=4
    assert pos["figure4"]-pos["linear"]<=2
    result={"pages":n,"page_numbers_verified":True,"positions":pos}
    print(json.dumps(result,indent=2))
    pdf.with_name("float-placement-audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--frozen-only",action="store_true")
    args=parser.parse_args()
    root=Path(__file__).resolve().parent
    verify_frozen(root)
    if not args.frozen_only:audit(root/"main.pdf")
