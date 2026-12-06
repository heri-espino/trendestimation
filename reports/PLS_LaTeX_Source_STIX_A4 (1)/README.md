# Smoothness-indexed PLS — mathematical study companion

Source: the supplied `main 4.pdf` (31-page manuscript by Heriberto Espino-Montelongo and Daniela Cortés-Toto).

## Structure
- `main.tex`: master LaTeX document; loads 38 separate proof/derivation files.
- `proofs/`: independently editable LaTeX fragments (compiled through `main.tex`). Each includes its manuscript correspondence when applicable.
- `main.pdf`: compiled study companion.
- `verify_examples.py`: independent exact symbolic verification of the four- and six-point examples (requires SymPy).

## Compile
With a TeX Live or MiKTeX installation, from this directory:

```sh
pdflatex -interaction=nonstopmode -halt-on-error main.tex
pdflatex -interaction=nonstopmode -halt-on-error main.tex
```

Or `latexmk -pdf main.tex`. In Overleaf, upload the archive contents and select `main.tex` as the main document. The source uses the `stix2` package (STIX Two Text and STIX Two Math), A4 paper, 32 mm margins, 12 pt text, and fully justified paragraphs with optical protrusion disabled. Install the standard TeX package `stix2-type1` if needed. No shell escape or manually bundled fonts are required.

## Verify exact examples

```sh
python -m pip install sympy
python verify_examples.py
```

The script checks exact deletion ratios, Taylor coefficients, curvature, stationary polynomial, Sturm sequence signs, root bracket, Gram eigenvalues, inverse and fixed-reference reconstruction. It is not a formal verification of every theorem. The manuscript's empirical illustrations are described, not independently rerun; external textbook theorems are cited and used rather than proved from first principles.

## Revision
Expanded elementary matrix algebra, norm identities, projection and whitening derivations, residual and leverage formulas, derivatives, and exact worked examples. All original proof files remain independently editable. The new algebra toolkit is `proofs/01a_algebra_toolkit.tex`. The header has no horizontal rule.
