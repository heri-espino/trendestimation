# CSDA Part I.2 — adaptive smoothing parameter selection

Independent companion draft to Part I; not Part II (weighted). Created from main, with no modifications to existing manuscripts or library. Working title and inherited author metadata are provisional pending coauthor review. No experiment rerun or journal submission.

## Evidence and reproducibility
- Experiment008 source commit `0d26c65269333da8aee5a162501f15c3f5caf809`; frozen result tree copied from `29db7bfdbcbe1d247c02e72be66e168e0d0fcdd9`.
- Experiment009 source commit `faf955051fa7377e07aebd3f7c4e51e1e1ecb923`; frozen result tree copied from `2d5fd4f9111be052efc599ddf50c79b996a8c618` (PC08 run 48686534835).
- Original scripts and dependencies (including Experiments005/006) are under paper/csda-numerical-methods-for-cv-I/experiments at those commits. Reproduce in a separate detached worktree at the original source SHA; do not execute the historical scripts in this companion's frozen output directories. For Experiment008/009 run original README instructions. Full raw outputs, manifests and original figures are retained here by identical Git tree objects. No 40-point result used as primary evidence.
- `python render_results.py` verifies manifest hashes (text LF/CRLF equivalence allowed), checks row counts and generates adaptive table. Compile main.tex using Elsevier CAS with STIX and BibTeX. PC08 scoped workflow runs compile only and commits PDF and diagnostics; no benchmarking.
- Review all rendered pages before submission. CRediT, funding, competing interests, Zenodo version, distinct publication scope and overlap with the existing Part I/PR176 require author confirmation. Do not merge without explicit authorization.

## Experiment010 extension
See [crossed protocol](experiments/experiment010/README.md). New measured results and PDF are pending successful PC08 execution. The prior PDF remains the last verified build.
