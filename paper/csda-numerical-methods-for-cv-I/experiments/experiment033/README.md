# Experiment033 — three-order publication integration

Source: spectral-pls-reproducibility commit 6017ba4a9e73e6533df243343cf9a4048a0cd558. This is a render-only manuscript update; do not execute any numerical benchmark. Raw timing blob a0f94c5e4fedaa9b47edbe36f8d5ba49eeec87b0. The 19,530 complete records have 19,530 unique parameter keys, 630 cells with 31 seeds each, 4,882,500 criterion evaluations, and 15,624 matching nonreference grid minima. Initial 6,045 records lack session metadata; archived original d=3 timings are not pooled. The current manuscript retains d=3 figures and tables in the main text; the supplement contains d=1,2 figures and tables. All three orders use identical axes and styling. Previous beta and forecast figures are retained conditionally on parity with new raw results; the renderer checks this. The legacy zero-reference comparison is explicitly labeled historical.

On the original PC08 Windows workstation from the trendestimation repo root:

~~~powershell
conda activate trendestimation
python paper/csda-numerical-methods-for-cv-I/experiments/experiment033/render.py --source ..\spectral-pls-reproducibility
~~~

Then compile main.tex and supplement.tex using pdflatex, bibtex main, and three additional main passes; compile supplement twice. Retain the original AwesomeFigures palette, markers and geometry, but use STIXGeneral (with STIX math) for all figure text to match the manuscript. The previous Arial figures remain archived until render-only replacement assets are generated and source-matched PDF builds are verified. Verify layouts, fonts, references and figures visually. Do not merge until source-matched PDFs and generated outputs are committed. The tables and audit are already derived from remote CSV data; numerical workloads were not rerun and no PDF build has yet been verified.
