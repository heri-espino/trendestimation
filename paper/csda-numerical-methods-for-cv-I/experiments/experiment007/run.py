"""Experiment007: recover elapsed-to-KKT-failure timings for the 40-point Banded runs.

This is a targeted diagnostic replay, not a rerun of Experiment005 or Experiment006.
It reuses the exact data, grid, implementation and KKT tolerance from frozen records.
"""
from __future__ import annotations
import csv
import hashlib
import importlib.util
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import scipy
from threadpoolctl import threadpool_limits, threadpool_info

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EXP5 = HERE.parent / "experiment005"
EXP6 = HERE.parent / "experiment006"
OUT = HERE / "outputs"
EXP5_OUT = EXP5 / "outputs"
EXP6_OUT = EXP6 / "outputs"

spec = importlib.util.spec_from_file_location("experiment006_run", EXP6 / "run.py")
exp6 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = exp6
spec.loader.exec_module(exp6)


def read_csv(path: Path):
    with path.open("r", newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def kkt_error(message: str) -> float:
    match = re.search(r"backward_error=([0-9.eE+-]+)", message)
    if match is None:
        raise RuntimeError(f"Could not parse KKT backward error: {message}")
    return float(match.group(1))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw5_path = EXP5_OUT / "raw_timings.csv"
    raw6_path = EXP6_OUT / "raw_timings.csv"
    raw5 = read_csv(raw5_path)
    raw6 = read_csv(raw6_path)

    manifest5 = json.loads((EXP5_OUT / "manifest.json").read_text(encoding="utf-8"))
    manifest6 = json.loads((EXP6_OUT / "manifest.json").read_text(encoding="utf-8"))
    if sha256(raw5_path) != manifest5["hashes"]["raw_timings.csv"]:
        raise RuntimeError("Experiment005 raw timing checksum mismatch")
    if sha256(raw5_path) != manifest6["input_hashes"]["raw_timings.csv"]:
        raise RuntimeError("Experiment006 does not reference this Experiment005 timing archive")
    if sha256(raw6_path) != manifest6["hashes"]["raw_timings.csv"]:
        raise RuntimeError("Experiment006 raw timing checksum mismatch")

    expected = {
        (int(row["n"]), int(row["seed"]), row["criterion"]): row
        for row in read_csv(EXP6_OUT / "banded_replay40.csv")
        if int(row["n"]) in (256, 512)
    }
    failures = [
        row for row in raw5
        if int(row["n"]) in (256, 512)
        and row["method"] == "Banded"
        and row["status"] == "failed"
    ]
    if len(failures) != 12:
        raise RuntimeError(f"Expected 12 publication-scope Banded failures, found {len(failures)}")

    output = []
    with threadpool_limits(limits=1):
        for original in failures:
            n = int(original["n"])
            seed = int(original["seed"])
            criterion = original["criterion"]
            _, _, y = exp6.old.data(n, seed)
            penalties = exp6.old.grid(n, exp6.D, 40)
            row, _, _ = exp6.search(n, seed, criterion, "Banded", penalties, y)

            if row["status"] != "failed" or row["failure_stage"] != "score":
                raise RuntimeError(
                    f"Expected the original Banded KKT termination at n={n}, "
                    f"seed={seed}, criterion={criterion}; got {row['status']}/{row['failure_stage']}"
                )
            if "PLS KKT failed" not in row["error"]:
                raise RuntimeError(f"Unexpected Banded failure: {row['error']}")

            key = (n, seed, criterion)
            prior = expected.get(key)
            if prior is None or str(row["failure_index"]) != str(prior["failure_index"]):
                raise RuntimeError(f"Failure-index replay mismatch for {key}")
            if row["error"] != prior["error"]:
                raise RuntimeError(f"KKT backward-error replay mismatch for {key}")

            error = kkt_error(row["error"])
            output.append({
                "n": n,
                "d": exp6.D,
                "seed": seed,
                "criterion": criterion,
                "method": "Banded",
                "status": "failed",
                "measurement": "instrumented_replay",
                "planned": 40,
                "attempted": int(row["attempted"]),
                "completed": int(row["completed"]),
                "failure_index": int(row["failure_index"]),
                "failure_lambda": float(row["failure_lambda"]),
                "setup_ms": float(row["setup_ms"]),
                "first_ms": float(row["first_ms"]),
                "elapsed_until_failure_ms": float(row["elapsed_until_failure_ms"]),
                "kkt_backward_error": error,
                "kkt_tolerance": 1e-7,
                "error": row["error"],
            })

    output.sort(key=lambda row: (row["n"], row["seed"], row["criterion"]))
    if len(output) != 12 or any(row["completed"] != row["attempted"] - 1 for row in output):
        raise RuntimeError("Incomplete or malformed Experiment007 replay output")
    if {row["n"] for row in output} != {256, 512}:
        raise RuntimeError("Unexpected publication sample sizes in replay")

    output_path = OUT / "banded_failures40.csv"
    write_csv(output_path, output)
    manifest = {
        "experiment": "Experiment007",
        "purpose": "Targeted elapsed-time replay of the 12 publication-scope 40-candidate Banded KKT failures",
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "runner_name": "PCAG103A-08",
        "platform": platform.platform(),
        "python": sys.version,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "threadpools": threadpool_info(),
        "difference_order": exp6.D,
        "sample_sizes": [256, 512],
        "seeds": [101, 102, 103],
        "criteria": ["cv", "gcv"],
        "candidate_count": 40,
        "searches": len(output),
        "kkt_tolerance": 1e-7,
        "input_hashes": {
            "experiment005_raw_timings.csv": sha256(raw5_path),
            "experiment006_raw_timings.csv": sha256(raw6_path),
            "experiment006_banded_replay40.csv": sha256(EXP6_OUT / "banded_replay40.csv"),
        },
        "output_hashes": {"banded_failures40.csv": sha256(output_path)},
        "interpretation": (
            "Elapsed time includes Banded setup and all completed scores up to KKT termination. "
            "These are instrumented replay timings, not the unrecorded wall times from Experiment005."
        ),
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Experiment007 complete: 12 targeted Banded 40-grid timing replays.", flush=True)


if __name__ == "__main__":
    main()
