# CSDA Part II — weighted fidelity

Part I citation is an immutable working manuscript, not a published paper. Preserve old weighted draft and Part I. Run `python experiments/run.py` in existing trendestimation Conda environment (NumPy, SciPy, Matplotlib, AwesomeFigures). Paper-local weighted.py is not a public package API. Experiment001: direct systems, 288 explicit deletion refits, nonzero mu, inverse, scaling, risk identities, predetermined heterogeneous peak example. Experiment002: 2 signals x 2 noise profiles x 100 paired seeds x 4 policies x 8 criteria = 12,800 selections; 12 independent calibration replicates, 0.15 variance shrinkage, d=2, mu=0. Full seed-level CSV and bootstrap contrasts. Known covariance and oracle information explicitly separated; no benchmark or forecasts. Reconstruct calibration samples using SeedSequence([20261209,signal_index,noise_index,seed]). PC08 builds and archives PDF. Review before merge or submission.

Experiment003 reads the frozen Experiment002 realizations and compares conditional exact risk with known-covariance and plug-in SURE at fixed targets. Run `python experiments/risk_calibration.py` after Experiment002. First complete experiment/build archive: results/csda-II-pc08-48361159783-a1; 12,800 selections, 24 identity cases and 288 deletion refits; 6-page predecessor PDF. The new build incorporates Experiment003; do not rerun Experiment002.


## Integration and reproducibility status

The independent Part II manuscript is being integrated as a separate paper directory;
Part I and the earlier weighted manuscript remain unchanged. The merge conflict
with the current mainline was resolved by a two-parent merge commit, preserving
both histories. The end matter now uses separate Elsevier-style headings for
CRediT, Funding, Declaration of competing interest, Data availability, Ethics,
and the generative-AI declaration. AI-assisted numerical/reproducibility coding
is also disclosed in the Methods section.

Experiment001, Experiment002 and Experiment003 outputs are frozen. In particular,
Experiment003 reuses Experiment002 realizations; do not rerun either experiment
for a manuscript-only rebuild. The source-matched compile-only PC08 workflow
will compile the manuscript from these archived outputs and update the PDF,
LaTeX log, font inventory, PDF metadata and SHA-256 record. The two experiment
workflows are manual-dispatch only to prevent accidental reruns on branch
integration. This remains a research draft, not a journal submission.


## Verified source-matched manuscript build (2026-12-10)

The compile-only PCAG103A-08 workflow [#48442721438](https://github.com/heri-espino/trendestimation/actions/runs/48442721438) compiled the updated manuscript from frozen Experiment001–003 outputs. Build source: `c05af1f1df06a3c51fa9a52c9c7412567f604171`. PDF: 7 pages, 346,677 bytes. SHA-256: `3603DA04BC2AE7D3CF3D2B7775FE0E6CDA209993B37358EC6D6845126973BA7B`. STIXGeneral and STIXMath are embedded; the hard column-margin audit passed, and cross-references stabilized after five TeX passes. The only remaining overfull-box log entry is attached to the CAS frontmatter command `\\maketitle`, not a body paragraph. No simulation or calibration experiment was rerun.

The compile-only workflow performs five TeX passes, verifies embedded STIX text/math fonts, rejects unresolved references, and checks that cross-reference labels have stabilized; it never invokes the experiment runners.
