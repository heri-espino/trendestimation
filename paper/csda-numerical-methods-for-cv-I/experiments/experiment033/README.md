# Experiment033 — three-order publication integration

Source: spectral-pls-reproducibility commit 6017ba4a9e73e6533df243343cf9a4048a0cd558. This is a render-only manuscript update; do not execute any numerical benchmark. Raw timing blob a0f94c5e4fedaa9b47edbe36f8d5ba49eeec87b0. The 19,530 complete records have 19,530 unique parameter keys, 630 cells with 31 seeds each, 4,882,500 criterion evaluations, and 15,624 matching nonreference grid minima. Initial 6,045 records lack session metadata; archived original d=3 timings are not pooled. The current manuscript retains d=3 figures and tables in the main text; the supplement contains d=1,2 figures and tables. All three orders use identical axes and styling. Previous beta and forecast figures are retained conditionally on parity with new raw results; the renderer checks this. The legacy zero-reference comparison is explicitly labeled historical.

## STIXGeneral preview for the current manuscript

On GitHub Actions, select **CSDA Part I STIX preview on PC08** and run it manually on
`main`. It uses the existing Windows archive and a temporary Python environment.
The workflow has read-only repository access. It uploads the eight figure PDFs,
both documents and their SHA-256 manifest only after all checks pass. The build
logs and BibTeX transcript are separate diagnostics.

For another VM, install Git, Python 3.11, pdfLaTeX and BibTeX with the manuscript's
TeX dependencies (including STIX). From the repository root, with the complete
`spectral-pls-reproducibility` v1.0.0 checkout next to it, run in PowerShell:

~~~powershell
$paper = 'paper/csda-numerical-methods-for-cv-I'
$work = Join-Path $env:TEMP ("csda-" + [guid]::NewGuid())
python -m venv "$work\venv"
& "$work\venv\Scripts\python.exe" -m pip install -r "$paper\requirements-stix.txt"
& "$work\venv\Scripts\python.exe" -B "$paper\build_stix.py" --source ..\spectral-pls-reproducibility --output "$work\preview"
~~~

The build reads the published timing records, forecast paths and stationary points.
It checks all 630 cells, reuses the Experiment031 illustrations and renders the six
Experiment033 logarithmic timing panels. The manuscript and supplement are typeset
in the new directory with copies of the existing sources and tables. The checked-in
figures and PDFs stay unchanged. No benchmark or smoothing-parameter search runs.
