# CSDA Part I.2 — adaptive smoothing parameter selection

Independent companion draft to Part I; not Part II (weighted). Created from main, with no modifications to existing manuscripts or library. Working title and inherited author metadata are provisional pending coauthor review. No experiment rerun or journal submission.

## Evidence and reproducibility
- Experiment008 source commit `0d26c65269333da8aee5a162501f15c3f5caf809`; frozen result tree copied from `29db7bfdbcbe1d247c02e72be66e168e0d0fcdd9`.
- Experiment009 source commit `faf955051fa7377e07aebd3f7c4e51e1e1ecb923`; frozen result tree copied from `2d5fd4f9111be052efc599ddf50c79b996a8c618` (PC08 run 48686534835).
- Original scripts and dependencies (including Experiments005/006) are under paper/csda-numerical-methods-for-cv-I/experiments at those commits. Reproduce in a separate detached worktree at the original source SHA; do not execute the historical scripts in this companion's frozen output directories. For Experiment008/009 run original README instructions. Full raw outputs, manifests and original figures are retained here by identical Git tree objects. No 40-point result used as primary evidence.
- `python render_results.py` verifies manifest hashes (text LF/CRLF equivalence allowed), checks row counts and generates adaptive table. Compile main.tex using Elsevier CAS with STIX and BibTeX. PC08 scoped workflow runs compile only and commits PDF and diagnostics; no benchmarking.
- Review all rendered pages before submission. CRediT, funding, competing interests, Zenodo version, distinct publication scope and overlap with the existing Part I/PR176 require author confirmation. Do not merge without explicit authorization.

## Experiment010 extension
See [crossed protocol](experiments/experiment010/README.md). Experiment010 completed on PC08 in [run 48771418330](https://github.com/heri-espino/trendestimation/actions/runs/48771418330): 1,344 searches, 58,717 attempts, 1,176 fully valid, 168 partial-domain (all Banded), 336 KKT rejections. Results and all vector figures are frozen. The source-matched 10-page PDF was published at commit `0787876c2567cecec68cd3947082a4cba35f5f48`. The subsequent fairness clarification updates only the manuscript and compile-only renderer/workflow: it reconstructs the twelve deterministic inputs (2,880 observations) and renders seed 101 in four panels; no timed experiment is repeated. See `generated/benchmark_series_manifest.json` for provenance after build. The reused seeds share noise prefixes across sizes; independent replications across n cannot be claimed. Broader signal/noise sensitivity is proposed, not measured.

## Prospective research campaign
[Full research protocol](RESEARCH_PROTOCOL.md) and [machine-readable factor plan](research_plan.json) declare Experiment011 onward before additional implementation or computation. Experiments008–010 are preliminary frozen evidence. No new jobs are triggered; the author must approve each pilot/full stage. All declared counts are planned, not results.

## Authorized visualization pilot
See [Experiment011](experiments/experiment011/README.md). Bounded 7,680-search pilot on 80 development series, 800-input registry, no full campaign or confirmation timing.

## Crossover visualization revision
Experiment011 completed 7,680 searches, 6,521 fully valid, 4,632 quality-qualified. Run 48943843364 produced the 14-page archived PDF. The new crossover postprocessor uses frozen raw.csv only; equality plots, near-parity band, locally interpolated zero contours restricted to fully qualifying rectangles, and qualification dashboard. No new numerical searches or confirmation. See experiments/experiment011/crossover_figures after successful PC08 render. No merge.

## Integrated figure interpretation
Author requested figures interleaved with substantive results discussion. `sections/interpreted_crossed_results.tex` and `sections/interpreted_pilot_results.tex` interpret all main figure families; original generated findings and raw outputs remain immutable. Methods contain data-generation figure, results proceed validity, objective geometry, resolution/quality, workload, pairing, coordinates and crossovers. CAS float fractions and local barriers control placement. `audit_figure_placement.py` checks caption-to-narrative distance and key raw counts. Compile-only PC08; no experiment rerun or merge.
