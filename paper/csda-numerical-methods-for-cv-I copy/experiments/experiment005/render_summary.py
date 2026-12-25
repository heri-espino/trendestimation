"""Render Experiment005 timing summaries from frozen records and Experiment007 replay timings."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
REPLAY40 = HERE.parent / "experiment007" / "outputs" / "banded_failures40.csv"
NS = (64, 128, 256, 512)
METHODS = ("SVD", "Right", "Gram", "Banded")


def read_csv(path):
    with path.open("r", newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_text(rows, d, agg, partial_rows=None):
    partial_rows = partial_rows or []
    publication_rows = [row for row in rows if int(row["n"]) in NS]
    lines = [
        r"\begin{table*}[t]", r"\centering\small",
        r"\caption{Median runtime in ms for the 40-candidate grid (first-score latency in parentheses), for $n\leq512$. Complete-search times are shown for completed runs; starred Banded entries are elapsed times to KKT termination.}",
        r"\label{tab:matched-timing}", r"\begin{tabular}{@{}rrllll@{}}",
        r"\toprule", r"$n$ & Criterion & SVD & Right-only & Gram & Banded\\", r"\midrule",
    ]
    for n in NS:
        for criterion in ("cv", "gcv"):
            cells = [str(n), criterion.upper()]
            for method in METHODS:
                subset = [
                    row for row in publication_rows
                    if int(row["n"]) == n and row["criterion"] == criterion and row["method"] == method
                ]
                if method == "Banded" and n in (256, 512):
                    timed = [
                        row for row in partial_rows
                        if int(row["n"]) == n and row["criterion"] == criterion
                    ]
                    if len(timed) != 3:
                        raise SystemExit(f"Expected three Experiment007 partial timings for n={n}, {criterion}")
                    cell = (
                        f"{median(float(row['elapsed_until_failure_ms']) for row in timed):.2f} "
                        f"({median(float(row['first_ms']) for row in timed):.2f})" + r"$^{*}$"
                    )
                else:
                    timed = [row for row in subset if row["total_ms"] not in ("", None)]
                    if timed:
                        cell = (
                            f"{median(float(row['total_ms']) for row in timed):.2f} "
                            f"({median(float(row['first_ms']) for row in timed):.2f})"
                        )
                        if any(row["status"] != "ok" for row in timed):
                            cell += r"$^{*}$"
                        elif len(timed) < 3:
                            cell += f" [{len(timed)}/3]"
                    elif subset:
                        cell = "-- [0/3]"
                    else:
                        cell = "--"
                cells.append(cell)
            lines.append(" & ".join(cells) + r"\\")
    lines.extend([
        r"\bottomrule", r"\end{tabular}", r"\par\smallskip",
        r"\begin{minipage}{.99\textwidth}", r"\footnotesize",
        r"$^{*}$ Banded values at $n=256,512$ are median elapsed times to KKT termination, not complete-search runtimes. The 40-point times come from an instrumented replay because Experiment005 did not save elapsed time on failure. Failure indices and KKT backward errors are reported in the Supplement.",
        r"\end{minipage}", r"\end{table*}",
    ])
    table = "\n".join(lines) + "\n"

    valid = [row for row in publication_rows if row["status"] == "ok"]
    boundary = sum(int(row["boundary"]) for row in valid)
    counts = {
        method: sum(row["status"] == "ok" for row in publication_rows if row["method"] == method)
        for method in METHODS
    }
    errors = [float(row["kkt_backward_error"]) for row in partial_rows]
    findings = (
        f"The pilot selects $d={d}$ (pooled signal RMSE {agg[d]:.4f}). "
        f"The publication range $n=64,128,256,512$ contains {len(publication_rows)} searches and 3,840 planned candidate evaluations. "
        f"{len(valid)} searches pass numerical parity checks; {boundary} valid searches select a grid boundary. "
        f"The method-wise valid counts (out of 24) are SVD {counts['SVD']}, right-only SVD {counts['Right']}, Gram {counts['Gram']} and Banded {counts['Banded']}. "
        f"The 12 Banded failures occur at $n=256,512$; the instrumented replay reproduces the failures at candidates 40 and 35, respectively. "
    )
    if errors:
        findings += (
            f"The replayed KKT backward errors range from {min(errors):.3e} to {max(errors):.3e}, "
            f"exceeding the unchanged $10^{{-7}}$ threshold. "
            "The starred table entries are elapsed times to failure, not completed-search runtimes. "
        )
    findings += (
        "Records for $n=1024,2048$ are retained in the raw archive but omitted from paper-facing tables and figures."
    )
    return table, findings + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="regenerate table/findings and update their manifest hashes")
    parser.add_argument("--check", action="store_true",
                        help="verify generated text and hashes (the default)")
    args = parser.parse_args()

    rows = read_csv(OUT / "raw_timings.csv")
    partial_rows = read_csv(REPLAY40)
    if len(partial_rows) != 12:
        raise SystemExit(f"Expected 12 Experiment007 replay records, found {len(partial_rows)}")
    pilot = json.loads((OUT / "pilot.json").read_text(encoding="utf-8"))
    d = int(pilot["selected_d"])
    agg = {int(key): float(value) for key, value in pilot["rmse"].items()}
    table, findings = render_text(rows, d, agg, partial_rows)
    outputs = {
        "benchmark_table.tex": table,
        "benchmark_findings.tex": findings,
    }
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if args.write:
        for name, content in outputs.items():
            (OUT / name).write_bytes(content.encode("utf-8"))
            manifest["hashes"][name] = hashlib.sha256((OUT / name).read_bytes()).hexdigest()
        manifest["banded_replay40_timing_sha256"] = digest(REPLAY40)
        manifest["banded_replay40_timing_source"] = "Experiment007 instrumented replay"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print("Regenerated 40-grid timing summary with starred Banded partial runtimes; no full benchmark rerun.")
        return

    if manifest.get("banded_replay40_timing_sha256") != digest(REPLAY40):
        raise SystemExit("Experiment007 replay timing hash mismatch in Experiment005 manifest")
    for name, content in outputs.items():
        path = OUT / name
        actual_text = path.read_text(encoding="utf-8")
        if actual_text != content:
            raise SystemExit(f"Frozen timing summary differs from raw records: {name}")
        if manifest["hashes"].get(name) != hashlib.sha256(path.read_bytes()).hexdigest():
            raise SystemExit(f"Manifest hash mismatch: {name}")
    print("Verified 40-grid timing summary, including Banded partial runtimes; no benchmark execution.")


if __name__ == "__main__":
    main()
