# Experiment006 — 1000-candidate matched search

Extends the 40-penalty Experiment005 without changing it. Same beta-mixture, d=3, n=64,128,256,512,1024,2048, seeds 101–103, one BLAS thread, method rotation, exact same endpoints, two criteria and four backends. Each search cold-starts, caches geometry within the grid, and uses 1000 logarithmically spaced finite penalties. No adaptive optimization. Planned 144 searches and 144000 candidate scores. Counts of attempted and completed scores, partial elapsed time and failure indices (one-based) retained. Strict original checks unchanged. Separate matrix/Gram/decomposition/projection timings; score time includes loop overhead. Completed Gram parity failures remain visible; incomplete banded searches cannot supply total times. Separate replay of only the 24 original failed 40-candidate banded runs identifies actual failure indices for the replay, not necessarily original runs. Plot of frozen forecasts sets left y limits [-1,6]; full errors unchanged. Supplement tables summarize each figure, with full series and individual raw records archived as CSV. No retuning, no library changes. Run from repository root with PYTHONPATH=src: conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment006/run.py. Source and hashes in outputs/manifest.json. PC08 workflow compiles paper and supplement. No merge without authorization.

## Completed results — PCAG103A-08 (2026-12-10)

**Run:** [GitHub Actions #48648430283](https://github.com/heri-espino/trendestimation/actions/runs/48648430283)  
**Source:** \`6a790c5f04a4f282a15bb4fd73d6dbc3d7a41bf1\`  
**Immutable results branch:** \`results/csda-I-grid1000-pc08-48648430283-a1\`  
**Results commit:** \`e811b0411c18d42114bc58ad8a5ea3609a3899e8\`

The job ran on runner ID 21 (\`PCAG103A-08\`), Windows 10 x64, Python 3.11.17, NumPy 2.4.6, SciPy 1.17.1 and one MKL/BLAS thread. It completed all 144 planned searches with 1,000 candidates per search.

| Backend | Completed searches | Passed parity | Parity failures | KKT/other failures |
|---|---:|---:|---:|---:|
| Full SVD | 36 | 36 | 0 | 0 |
| Right-only SVD | 36 | 36 | 0 | 0 |
| Gram eigendecomposition | 36 | 30 | 6 | 0 |
| Banded Cholesky | 12 | 12 | 0 | 24 |

There were 141,098 attempted candidate evaluations and 141,074 finite completed scores. In total, 120 searches reached the selected fit and 114 passed the unchanged numerical checks.

**Findings.**

- Right-only DGESVD had lower median total runtime than full DGESVD in all 12 sample-size/criterion cells.
- Gram eigendecomposition passed at $n\\leq1024$. At $n=2048$, all six searches completed but failed fit parity: relative fit errors ranged from $9.86\\times10^{-6}$ to $1.89\\times10^{-5}$, exceeding the unchanged $2\\times10^{-6}$ tolerance. Score discrepancies were smaller; fit agreement is the binding check.
- Banded Cholesky completed and passed at $n=64,128$. At $n\\geq256$, all 24 searches stopped at the existing KKT threshold. In the 1,000-point grid, failures occurred at candidate 984 or 986 for $n=256$, candidate 857 for $n=512$, and candidate 837 for $n=1024,2048$.
- A separate instrumented replay of the 24 original 40-point Banded failures reproduced all 24, with failure indices 34–40. Experiment005 itself did not retain those indices, so these are replay measurements, not retroactive measurements of the original run.
- The 1,000-point grid is a denser finite workload, not a certificate of the continuous global minimizer. No tolerance was relaxed and no library code was changed.

The exact medians, first-score latencies, completed-candidate counts and flags are in \`outputs/table1000.tex\` and \`outputs/counts1000.tex\`. Stage timings are in \`outputs/stages_cv.tex\` and \`outputs/stages_gcv.tex\`; every raw search is in \`outputs/raw_timings.csv\`, and all candidate scores are in \`outputs/candidate_scores.csv\`.

**Manuscript build.** The source-matched main paper compiled to 16 pages (630,426 bytes); the supplement compiled to 8 pages (188,976 bytes). STIX fonts are embedded. Both hard column-margin checks passed, with no overfull body paragraphs above 0.5 pt and no unresolved references/citations in the final logs. Main PDF SHA-256: \`DE61DFC490573265C261B16933BCEAC75D2EBB6E722E6F8B2A106D2536439829\`. Supplement SHA-256: \`9B9532859DFA408095382E9FD7669D63EFE885699C09EFFAFE30911C07258E1F\`.

**Next.** Review the 1,000-point tables and PDFs; investigate the large-$n$ Gram fit-parity discrepancy and Banded KKT termination without relaxing tolerances. Do not rerun Experiment005 or Experiment006 unless a specific diagnostic question justifies a new sequential experiment. PR #176 remains open; this results branch is archival and has not been merged.

Reproduce from the repository root with the existing \`trendestimation\` Conda environment:
\`\`\`powershell
$env:PYTHONPATH = (Join-Path $PWD "src")
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment006/run.py
\`\`\`
