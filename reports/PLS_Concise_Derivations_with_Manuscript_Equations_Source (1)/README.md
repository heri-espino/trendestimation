# PLS Concise Mathematical Derivations with Main-Manuscript Equation References

A 10-page, self-contained mathematical companion to *Spectral and structured algorithms for smoothness-indexed penalized least-squares selection*.

The companion reproduces the relevant equations and explicitly identifies their original equation numbers from the 31-page main manuscript. A crosswalk on the first page maps topics to original equation ranges. This avoids switching documents to look up referenced formulas.

## Build

Requires LaTeX, `latexmk`, `pdflatex`, and the `stix2` package.

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error PLS_Concise_Derivations_with_Manuscript_Equations.tex
```

The document uses STIX Two Text and Math, A4 paper, justified paragraphs, and compact equation references.
