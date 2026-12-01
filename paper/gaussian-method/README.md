# Gaussian variance-ratio selection and relative precision for finite-difference penalized least squares with a prescribed reference

Independent working manuscript; not submitted. Statistical likelihood and precision only. The fixed-mu Gaussian contrast is REML, not full ML or joint estimated-mu REML. Prior art Patterson--Thompson, Wahba, Wood, Biessy and Guerrero retained. Boundary limits and analytic score are explicit algebraic derivations for review.

## Provenance
Source repository revision: `5df299b8961ea3a1a8f29af2153e917b66b1a37e`. The unified manuscript and historical papers are unchanged. Original figure, JSON, CSVs, and renderer: `paper/csda-unified-theory/figures/`; retained copies under `figures/`. The renderer is provenance only; do not run it for compilation.

Existing CAS v2.4 files and both original BibTeX databases copied byte-for-byte. Figure files copied from existing Git blobs; no figure regeneration or numerical experiments.

## Build
From this directory run `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` or `pdflatex -interaction=nonstopmode -halt-on-error main.tex`, `bibtex main`, then three pdflatex passes. The ZIP should contain main.tex, both bibliographies, CAS template, thumbnails, figures, main.pdf and README. Verify no unresolved references/citations and inspect PDF pages before submission. Author declarations and novelty review remain pending.
