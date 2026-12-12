

## Final Banded partial-time publication update (2026-12-10)

The 1000-grid Banded failures already retained elapsed-to-failure times. The final manuscript now reports their medians: at n=256, 1411.45 ms (CV) and 1044.35 ms (GCV); at n=512, 2447.09 ms (CV) and 1793.00 ms (GCV). First-score latencies are 2.21, 1.83, 4.24 and 3.46 ms. The KKT backward-error range is 1.009e-7 to 1.093e-7, exceeding the unchanged 1e-7 threshold. Failure locations and completed counts remain in the raw records and are tabulated in the Supplement. The final timing figure marks these partial runtimes with asterisks; they are not complete-search times.

The final source-matched build is [Actions #48673884822](https://github.com/heri-espino/trendestimation/actions/runs/48673884822), archived on results/csda-I-publication-n512-pc08-48673884822-a1. The six-size raw archive remains intact; the publication only displays n=64,128,256,512.
# Experiment006 — 1000-candidate matched search

## Experimental archive

Experiment006 extends the 40-penalty Experiment005 without changing it. The full numerical design used the beta-mixture signal, selected difference order $d=3$, sample sizes $n=64,128,256,512,1024,2048$, seeds 101–103, one BLAS thread, rotated method order, two criteria (CV and GCV), four backends, and 1000 logarithmically spaced finite penalties. It executed 144 searches and preserved every attempted and completed score, timing stage, numerical status and failure location.

The immutable PCAG103A-08 execution is [GitHub Actions #48648430283](https://github.com/heri-espino/trendestimation/actions/runs/48648430283). Its original complete output archive remains on results/csda-I-grid1000-pc08-48648430283-a1; this source branch carries the same frozen raw outputs. No numerical experiment is rerun by the publication renderer.

## Publication scope

The author has selected the four-size publication range:

\[
n\in\{64,128,256,512\}.
\]

All paper-facing timing tables, timing curves, violin/box plots, candidate-count tables and stage tables are rendered only for these four sizes. The original $n=1024,2048$ observations remain in outputs/raw_timings.csv, outputs/candidate_scores.csv, outputs/banded_replay40.csv and the original complete manifest. They are deliberately excluded from the current manuscript's figures and numerical comparisons; no rows are deleted and no results are reclassified.

Within the publication range there are 96 planned searches and 96,000 planned candidate evaluations. The frozen archive records 95,054 attempted candidates, 95,042 finite completed scores, 84 searches reaching a selected fit, and 84 passing the unchanged numerical checks. Full SVD, right-only SVD and Gram each pass 24/24 searches; Banded passes 12/24. All 12 Banded KKT failures occur at $n=256$ or $512$.

The 40-candidate Experiment005 replay localizes the Banded failure at candidate 40 for $n=256$ and candidate 35 for $n=512$. In the 1000-candidate grid, failures occur at candidate 984 or 986 for $n=256$, and candidate 857 for $n=512$. The failed candidate is counted as attempted but not completed. The KKT tolerance remains $10^{-7}$; no tolerance was changed.

## Render-only reproduction

From the repository root, with the existing trendestimation Conda environment:

~~~powershell
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment005/render_summary.py --write
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment006/render_publication.py --write
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment005/render_summary.py --check
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment006/render_publication.py --check
~~~

These commands only read frozen records and regenerate paper-facing tables and figures. They do not call timing(), replay(), data(), or any benchmark search. The full experiment can be independently reproduced with run.py, but that is a separate numerical rerun and is not required for this editorial update.

The renderer updates output hashes in both manifests. Raw CSV files are retained byte-for-byte. The figure files are vector PDF/SVG plus PNG previews. The 40-point timing violin plot has four panels, one per publication sample size; the 1000-point timing plot likewise uses only the four reported sizes. The beta-mixture forecast figure and its $[-1,6]$ vertical display range are unchanged.

## Files

- outputs/raw_timings.csv: all 144 full six-size searches.
- outputs/candidate_scores.csv: all computed candidate profiles, including larger sizes.
- outputs/banded_replay40.csv: complete replay archive; larger-size rows retained.
- outputs/banded_replay40_publication.csv: publication-range replay subset.
- outputs/table1000.tex, outputs/counts1000.tex, outputs/stages_cv.tex, outputs/stages_gcv.tex: paper-facing tables for $n\leq512$.
- outputs/kkt_failures.tex: seed-level failure locations.
- outputs/timing1000.pdf/.svg/.png: publication-range timing figure.
- README.md and manifest.json: protocol, provenance and checksums.

The main manuscript and Supplement compile on PCAG103A-08 using the source-matched workflow. PR #176 remains open; do not merge or submit without author authorization.


## Banded partial elapsed times in publication outputs

The 1000-candidate raw records already contain elapsed_until_failure_ms for all 12 publication-scope Banded KKT failures. Experiment007 separately recovers elapsed-to-failure times for the 12 corresponding 40-candidate cases without rerunning either full experiment. The renderer includes both sets of partial times in the main timing plots, the violin/box plot, and the timing tables, with asterisks. The Supplement reports each failed run's partial elapsed time, failure index, completed candidate count, and dimensionless KKT backward error. The 40-point replay values are explicitly distinguished from original Experiment005 wall times.

The exact replay command is:

~~~powershell
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment007/run.py
~~~

This targeted diagnostic executes only 12 Banded searches (n=256,512; seeds 101–103; CV/GCV). It preserves the original $10^{-7}$ KKT threshold and verifies the previous failure index and error before recording timings.
