"""Recompute Figure 1 with the companion package in the adjacent checkout."""
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    package = Path(__file__).resolve().parents[3] / "spectral-pls-reproducibility"
    subprocess.run(
        [sys.executable, "-m", "experiments.cv_nonconvexity.run", "--beta-only",
         "--output", str(Path.cwd() / "runs" / "figure1")],
        cwd=package, check=True,
    )
