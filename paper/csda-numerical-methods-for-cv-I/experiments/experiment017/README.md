# Experiment017 — matched empirical-reference timing

Purpose: replace the fixed-zero timing study (014/015) with an observed-difference reference without overwriting the original controls. Uses the Experiment016 fold-aware deletion and corrected trace. Five methods, d=3 (held fixed for comparability, not reselected), n=32,64,128,256,512, seeds 101–103, known sigma²=.25, exact archived Experiment014 interior grids M=100,400. Separate criterion searches, 450 primary and 90 relaxed banded searches, 135000 scheduled scores (112500 primary). Common inverse mapping reused from archive and excluded. Banded checks fit and reference-response scaled residuals at strict 1e-7 and relaxed 1e-6, with independent score/selected-index/fit parity at 2e-6. This is not identical KKT protocol to 014/015; no causal timing ratio across experiments. Stop on numerical failure and archive partial scores. Setup includes reference and fold estimation when required. Backend rotation is deterministic. SVD/Right/Gram use O(r) GCV/SURE, CV observation-level products. Banded selected inverse is Python; dense methods use compiled kernels. No claim of universal speed ranking.

Reproduce from repo root (environment trendestimation, PYTHONPATH=src):
```
python paper/csda-numerical-methods-for-cv-I/experiments/experiment017/run.py
python paper/csda-numerical-methods-for-cv-I/experiments/experiment017/render.py
```
Outputs are immutable once created; use new experiment or clean checkout for replication. Workflow checks source and runner identity, frozen previous outputs, exact small-instance parity, then archives generated CSVs, manifest, tables/figures and build provenance. No merge without author approval. Current publication PDF remains Experiment016 until Experiment017 integration is verified.
