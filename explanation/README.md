# Spectral PLS reading companion

Open [main.pdf](main.pdf) for the combined unweighted and weighted guide, or edit [main.tex](main.tex). The document is a pedagogical companion to the 20-page unified CSDA manuscript, pages 2–4, with its equation numbering preserved. It answers the author's original nine questions and the follow-up questions on the particular polynomial and orthogonal projections.

## Build

From the repository root:

```sh
cd explanation
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
sha256sum main.tex weighted.tex weighted_pls.py test_weighted_pls.py main.pdf
```

Requires a standard TeX Live installation with Latin Modern, AMS, booktabs, microtype, TikZ, hyperref and latexmk. No external figures, bibliography downloads, Python packages, or benchmark data are needed for LaTeX compilation. The optional algebra checks require NumPy and SciPy.

The local build compiled and rendered all eight pages, and the exact worked nonzero-reference example was checked against the normal equations. [Hosted build 46633322802](https://github.com/heri-espino/trendestimation/actions/runs/46633322802) compiled the same source and committed the PDF plus [SHA256SUMS](SHA256SUMS). The local and hosted PDF bytes may differ because of TeX versions and timestamps; the source SHA-256 matches exactly.

## Scope and handoff

This folder is independent of the canonical manuscripts and frozen experiments. No library implementation, manuscript, measured result, or existing workflow was modified. The temporary build workflow is scoped to this branch and the companion source only; it must not be repurposed to run research experiments. The Demmler–Reinsch discussion uses the modern equivalent formulation rather than a transcription of the original 1975 full text. No novelty claim is made for classical identities. For future additions, retain the manuscript equation references, explicit dimension checks, and distinction between observation noise and difference deviations; recompile the PDF and refresh its source-matched hashes.

## Weighted extension

The final chapter is included from [weighted.tex](weighted.tex). It derives whitening for fixed symmetric positive definite weights, weighted projections, exact shift-free reconstruction, left-Gram and generalized eigen alternatives, EDF, smoothness, diagnostics, a Gaussian contrast likelihood, and a hand-calculated example. Zero weights are explicitly outside the whitening assumptions.

Run the independent educational implementation and checks:

```sh
cd explanation
python weighted_pls.py
python -m unittest -v test_weighted_pls
```

The branch-scoped CI runs these checks before compiling and publishing the combined PDF and source hashes. This is documentation and deterministic algebra verification, not a change to the production library or a timing experiment. The original eight-page build remains available in the branch history (commit 7154748).
