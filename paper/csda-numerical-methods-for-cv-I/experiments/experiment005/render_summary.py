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
NS = (64, 128, 256, 512, 1024, 2048)
METHODS = ("SVD", "Right", "Gram", "Banded")


def render_text(rows, d, agg):
    lines = [
        r"\begin{table*}[t]",
        r"\centering\small",
        r"\caption{Median complete-search time in ms (first-score latency in parentheses); each cell has three attempted realizations. An asterisk marks a failed numerical check.}",
        r"\label{tab:matched-timing}",
        r"\begin{tabular}{@{}rrllll@{}}",
        r"\toprule",
        r"$n$ & Criterion & SVD & Right-only & Gram & Banded\\",
        r"\midrule",
    ]
    for n in NS:
        for criterion in ("cv", "gcv"):
            cells = [str(n), criterion.upper()]
            for method in METHODS:
                subset = [
                    row for row in rows
                    if int(row["n"]) == n
                    and row["criterion"] == criterion
                    and row["method"] == method
                ]
                timed = [row for row in subset if row["total_ms"] not in ("", None)]
                if timed:
                    total = median(float(row["total_ms"]) for row in timed)
                    first = median(float(row["first_ms"]) for row in timed)
                    cell = f"{total:.2f} ({first:.2f})"
                    if any(row["status"] != "ok" for row in timed):
                        cell += r"$^{*}$"
                    elif len(timed) < 3:
                        cell += f" [{len(timed)}/3]"
                elif any("PLS KKT failed" in row.get("error", "") for row in subset):
                    cell = r"KKT fail$^{*}$"
                elif subset:
                    cell = "-- [0/3]"
                else:
                    cell = "--"
                cells.append(cell)
            lines.append(" & ".join(cells) + r"\\")
    lines.extend([
        r"\bottomrule",
        r"\end{tabular}",
        r"\par\smallskip",
        r"\begin{minipage}{.99\textwidth}",
        r"\footnotesize",
        r"$^{*}$ Gram at $n=2048$ completed all three realizations for each criterion but failed fit parity; the displayed medians are retained for transparency and excluded from validated comparisons. Banded at $n\geq256$ failed its KKT check before completing a search, so no complete-search runtime is available.",
        r"\end{minipage}",
        r"\end{table*}",
    ])
    table = "\n".join(lines) + "\n"

    valid = [row for row in rows if row["status"] == "ok"]
    boundary = sum(int(row["boundary"]) for row in valid)
    gram_failed = [
        row for row in rows
        if row["n"] == "2048" and row["method"] == "Gram"
        and row["status"] == "parity_failed"
    ]
    banded_kkt = [
        row for row in rows
        if row["method"] == "Banded" and "PLS KKT failed" in row.get("error", "")
    ]
    gram_count = "six" if len(gram_failed) == 6 else str(len(gram_failed))
    findings = (
        f"The pilot selects $d={d}$ (pooled signal RMSE {agg[d]:.4f}). "
        f"{len(valid)} of {len(rows)} searches pass numerical parity checks; "
        f"{boundary} valid searches select a grid boundary. "
        f"The timing table reports medians from validated runs and retains the "
        f"completed Gram timings at $n=2048$ with an asterisk: all {gram_count} "
        f"CV/GCV runs fail the relative-fit tolerance and are excluded from validated "
        f"comparisons and timing plots. Banded Cholesky at $n\\geq256$ is marked as a "
        f"KKT failure because all {len(banded_kkt)} searches terminate before a "
        f"complete timing is recorded. Raw failures and all computed profiles are retained.\n"
    )
    return table, findings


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
