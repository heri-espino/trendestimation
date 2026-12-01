# Spectral computation and numerical reliability of cross-validation and residual information criteria for finite-difference smoothing

Independent working manuscript; not submitted. Numerical study only. The previous archived campaign evaluated five criteria; this paper reports only CV, GCV, AICc and residual BIC. The source paper and raw Experiment004 archives are preserved. No timing or score-accuracy study is implied by fit-accuracy validation.

## Provenance
Source repository revision: `5df299b8961ea3a1a8f29af2153e917b66b1a37e`. The unified manuscript and historical papers are unchanged. Frozen pilot: `paper/benchmarks/experiment004/runs/pilot-hosted-40826487736/`; precision reference: `validation-hosted-40828581992/`; nine solvers and restricted BIC: `stable-hosted-40830375100/` (same experiment004/runs prefix). Original figures: `paper/csda-spectral-smoothness/figures/`.

Existing CAS v2.4 files and both original BibTeX databases copied byte-for-byte. Figure files copied from existing Git blobs; no figure regeneration or numerical experiments.

## Build
From this directory run `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` or `pdflatex -interaction=nonstopmode -halt-on-error main.tex`, `bibtex main`, then three pdflatex passes. The ZIP should contain main.tex, both bibliographies, CAS template, thumbnails, figures, main.pdf and README. Verify no unresolved references/citations and inspect PDF pages before submission. Author declarations and novelty review remain pending.
