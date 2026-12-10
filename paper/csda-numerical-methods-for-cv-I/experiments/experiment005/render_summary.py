"""Render and verify the Experiment005 timing summary from frozen raw records.

This module never runs the numerical benchmark. Use --write to regenerate only
the LaTeX summary files from outputs/raw_timings.csv and outputs/pilot.json;
use --check to verify those files and their manifest hashes.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
NS = (64, 128, 256, 512)
METHODS = ("SVD", "Right", "Gram", "Banded")


def render_text(rows, d, agg):
    publication_rows = [row for row in rows if int(row["n"]) in NS]
    lines = [
        r"\begin{table*}[t]", r"\centering\small",
        r"\caption{Median complete-search time in ms (first-score latency in parentheses) for $n\leq512$; three realizations are scheduled per cell. An asterisk marks a KKT failure before search completion.}",
        r"\label{tab:matched-timing}", r"\begin{tabular}{@{}rrllll@{}}",
        r"\toprule", r"$n$ & Criterion & SVD & Right-only & Gram & Banded\\", r"\midrule",
    ]
    for n in NS:
        for criterion in ("cv", "gcv"):
            cells = [str(n), criterion.upper()]
            for method in METHODS:
                subset = [row for row in publication_rows if int(row["n"]) == n and row["criterion"] == criterion and row["method"] == method]
                timed = [row for row in subset if row["total_ms"] not in ("", None)]
                if timed:
                    cell = f"{median(float(row['total_ms']) for row in timed):.2f} ({median(float(row['first_ms']) for row in timed):.2f})"
                    if any(row["status"] != "ok" for row in timed): cell += r"$^{*}$"
                    elif len(timed) < 3: cell += f" [{len(timed)}/3]"
                elif any("PLS KKT failed" in row.get("error", "") for row in subset):
                    cell = r"KKT fail$^{*}$"
                elif subset: cell = "-- [0/3]"
                else: cell = "--"
                cells.append(cell)
            lines.append(" & ".join(cells) + r"\\")
    lines.extend([
        r"\bottomrule",r"\end{tabular}",r"\par\smallskip",
        r"\begin{minipage}{.99\textwidth}",r"\footnotesize",
        r"$^{*}$ Banded Cholesky at $n=256$ and $512$ failed the $10^{-7}$ KKT backward-error check before completing all candidates; no complete-search runtime is available. The $n=1024,2048$ records remain archived but are excluded from this publication table.",
        r"\end{minipage}",r"\end{table*}",
    ])
    table = "\n".join(lines) + "\n"
    valid = [row for row in publication_rows if row["status"] == "ok"]
    boundary = sum(int(row["boundary"]) for row in valid)
    counts = {method: sum(row["status"] == "ok" for row in publication_rows if row["method"] == method) for method in METHODS}
    findings = (
        f"The pilot selects $d={d}$ (pooled signal RMSE {agg[d]:.4f}). "
        f"The publication range $n=64,128,256,512$ contains {len(publication_rows)} searches and 3,840 planned candidate evaluations. "
        f"{len(valid)} searches pass numerical parity checks; {boundary} valid searches select a grid boundary. "
        f"The method-wise valid counts (out of 24) are SVD {counts['SVD']}, right-only SVD {counts['Right']}, Gram {counts['Gram']} and Banded {counts['Banded']}. "
        f"The 12 Banded failures occur at $n=256,512$ and terminate at the KKT check. "
        f"Records for $n=1024,2048$ are retained in the raw archive but omitted from paper-facing tables and figures."
    )
    return table, findings + "\n"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="regenerate the table/findings and update their manifest hashes")
    parser.add_argument("--check", action="store_true",
                        help="verify generated text and hashes (the default)")
    args = parser.parse_args()

    rows = list(csv.DictReader((OUT / "raw_timings.csv").open(
        "r", newline="", encoding="utf-8"
    )))
    pilot = json.loads((OUT / "pilot.json").read_text(encoding="utf-8"))
    d = int(pilot["selected_d"])
    agg = {int(key): float(value) for key, value in pilot["rmse"].items()}
    table, findings = render_text(rows, d, agg)
    outputs = {
        "benchmark_table.tex": table,
        "benchmark_findings.tex": findings,
    }
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    # The PC08 workflow verifies every frozen input against the full manifest
    # before invoking this renderer. Here we verify the derived summary itself.
    if args.write:
        for name, content in outputs.items():
            (OUT / name).write_bytes(content.encode("utf-8"))
            manifest["hashes"][name] = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print("Regenerated timing table/findings from frozen raw records; no benchmark execution.")
        return

    for name, content in outputs.items():
        path = OUT / name
        actual_text = path.read_text(encoding="utf-8")
        if actual_text != content:
            limit = min(len(actual_text), len(content))
            mismatch = next((i for i in range(limit) if actual_text[i] != content[i]), limit)
            lo, hi = max(0, mismatch - 50), mismatch + 100
            raise SystemExit(
                f"Frozen timing summary differs from raw records: {name}; "
                f"expected_len={len(content)}, actual_len={len(actual_text)}, "
                f"first_mismatch={mismatch}, expected={content[lo:hi]!r}, "
                f"actual={actual_text[lo:hi]!r}"
            )
        digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        if manifest["hashes"].get(name) != digest:
            raise SystemExit(f"Manifest hash mismatch: {name}")
    print("Verified timing table/findings against frozen raw records; no benchmark execution.")


if __name__ == "__main__":
    main()
