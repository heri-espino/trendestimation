"""Validate frozen records and derive the Part I.2 adaptive table without rerunning benchmarks."""
import csv
from pathlib import Path
from collections import Counter
import json
import hashlib
ROOT=Path(__file__).resolve().parent
def rows(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def verify(folder):
    manifest=json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for name,expected in manifest["hashes"].items():
        content=(folder/name).read_bytes()
        alternatives=[content]
        if Path(name).suffix in {".csv",".tex",".json",".svg"}:
            lf=content.replace(b"\r\n",b"\n")
            alternatives.extend([lf,lf.replace(b"\n",b"\r\n")])
        if not any(hashlib.sha256(x).hexdigest()==expected for x in alternatives):
            raise RuntimeError(f"Frozen asset mismatch: {folder/name}")
    return manifest
e8=ROOT/"experiments/experiment008/outputs"
e9=ROOT/"experiments/experiment009/outputs"
verify(e8);verify(e9)
assert len(rows(e8/"raw_timings.csv"))==144
assert len(rows(e8/"optimizer_raw.csv"))==216
raw=rows(e9/"raw.csv")
summary=rows(e9/"summary.csv")
assert len(raw)==192 and len(summary)==64
assert sum(int(x["full_valid"]) for x in summary)==168
assert sum(int(x["selected_fit_valid"]) for x in summary)==192
assert sum(int(x["score_failures"]) for x in summary)==48
assert len(rows(e9/"evaluations.csv"))==7746
out=ROOT/"generated";out.mkdir(exist_ok=True)
lines=[r"\begin{table*}[t]",r"\centering\small",
r"\caption{Median adaptive elapsed times (ms), three paired seeds per cell. B denotes bounded Brent; N denotes safeguarded Newton. Asterisks indicate partial-domain searches, not validated complete-domain runtimes.}",
r"\label{tab:adaptive}",r"\begin{tabular}{@{}rlrrrrrrrr@{}}",r"\toprule",
r"$n$ & Criterion & \multicolumn{2}{c}{SVD} & \multicolumn{2}{c}{Right-only} & \multicolumn{2}{c}{Gram} & \multicolumn{2}{c}{Banded}\\",
r" & & B & N & B & N & B & N & B & N\\",r"\midrule"]
for n in (64,128,256,512):
    for c in ("cv","gcv"):
        cells=[str(n),c.upper()]
        for b in ("SVD","Right","Gram","Banded"):
            for o in ("Brent-bounded","Newton"):
                row,=[x for x in summary if int(x["n"])==n and x["criterion"]==c and x["backend"]==b and x["optimizer"]==o]
                cells.append(f'{float(row["median_elapsed_ms"]):.2f}'+(r"$^*$" if int(row["full_valid"])<int(row["attempts"]) else ""))
        lines.append(" & ".join(cells)+r"\\")
lines += [r"\bottomrule",r"\end{tabular}",r"\end{table*}"]
(out/"adaptive_table.tex").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("Frozen data verified; 192 adaptive searches, 168 full, 192 selected-fit valid, 48 rejected attempts.")
