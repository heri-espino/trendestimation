# Compile every manuscript on PC08

This is a **LaTeX-only, manually dispatched GitHub Actions workflow**. It
compiles the existing manuscript sources and archived figures/tables. It does
not rerender figures, redownload NGSIM data, choose smoothing parameters, run
Experiment011 or start any timing benchmark.

- Workflow: [Compile research manuscripts on PC08](../.github/workflows/compile-papers-pc08.yml)
- Builder: [scripts/build_papers_pc08.py](../scripts/build_papers_pc08.py)
- Workstation: **PCAG103A-08** (pc08), Windows x64
- Existing Conda environment: **trendestimation**
- Conda installation: C:\Users\175199\AppData\Local\miniconda3

## Run on GitHub

Navigate to **Actions → Compile research manuscripts on PC08 (Conda
trendestimation) → Run workflow**. Select **all** (default) to compile
seven source entrypoints sequentially, or select one of these IDs:

| Input | Main source | Scope |
| --- | --- | --- |
| csda-a | paper/csda-spectral-smoothness/main.tex | CSDA numerical accuracy |
| csda-b | paper/csda-computational-costs/main.tex | CSDA computational theory |
| springer | paper/main.tex | Canonical Springer Computational Statistics |
| ngsim | paper/ngsim-jerk-case-study/main.tex | Vehicle trajectory application |
| direct-weights | paper/direct-spectral-weights/main.tex | Additional theoretical draft |
| historical-springer | paper/computational-statistics-submission/main.tex | Historical full manuscript |
| historical-sncs | paper/computational-statistics-submission/sncs_main.tex | Historical SNCS draft |

The two historical entries are preserved for reproducibility, not recommended
as separate submissions. The seven LaTeX targets are compiled in one job to
avoid competing compile processes on the same machine. This workflow has
**manual dispatch only**: a push or PR does not occupy PC08.

## Existing workstation prerequisites

1. The PC08 self-hosted runner must be **online**. Its existing installation
   was designed to operate while its university Windows user is logged in.
2. The Conda executable at
   C:\Users\175199\AppData\Local\miniconda3\Scripts\conda.exe and the
   existing environment at
   C:\Users\175199\AppData\Local\miniconda3\envs\trendestimation must
   exist. The workflow uses **conda run -n trendestimation** and does not
   install or update anything.
3. The existing system TeX toolchain must expose **latexmk, pdflatex, and
   bibtex** on PATH. MiKTeX and the Perl required by latexmk are external
   to the Conda environment. A missing tool fails with a diagnostic; no
   package installation is attempted.
4. GitHub currently has evidence of standard labels
   **self-hosted, Windows, X64**, and the workflow verifies
   **RUNNER_NAME = PCAG103A-08** before proceeding. The runner name
   is *not* automatically a label. If multiple self-hosted Windows
   machines exist, assign the explicit custom label **pc08** in
   Settings → Actions → Runners and also add that label to
   the workflow's runs-on list. Without a dedicated label, another
   Windows runner could be assigned and will refuse to execute.

## Springer generated-input recovery

The first PC08 run (41985165397) compiled six of seven papers.
The canonical Springer source failed because paper/criteria_table.tex
was absent. Inspection also identified a missing NOAA carbon-dioxide figure
at paper/figures/mauna_loa_1990_2026_09.pdf.

For a clean checkout, the compilation helper now:
1. Copies the original tracked paper/criteria_table.example.tex into
   paper/criteria_table.tex, only if that file is absent.
2. If the NOAA figure is absent, reconstructs its 441-month fitted data
   from the frozen source CSV using the existing original script, then
   executes the existing AwesomeFigures figure-only renderer. No network
   download or computational benchmark is performed.
3. Records the preparation commands in springer-preparation.log and
   archives the input table, figure, derived data, and provenance JSON
   with the compiled PDF on the distinct Git results branch.

These operations reproduce a predeclared descriptive figure, not new
scientific measurements. The six successfully compiled PDFs from
the first run remain preserved in their original results branch.

## Manuscript source and result isolation

CSDA A, CSDA B, NGSIM and direct spectral weights copy the exact
author-provided Elsevier CAS v2.4 class, shared style and bibliography
style from paper/els-cas-templates into the temporary checkout.
Springer entrypoints retain their existing sn-jnl class.

The builder uses **latexmk -pdf -g** (force a fresh compile),
noninteractive mode, and failure on LaTeX errors. No experiment or
figure renderer is invoked. One failure does not suppress compilation
of the other papers. Previous tracked PDFs are **never reported as a
successful new compile** when a new build fails.

An Actions artifact named
pc08-papers-(selection)-(run-id)-a(attempt) contains separate PDF and
log files for each successful attempt and a build_manifest.json listing
source commit, runner, Python/Conda paths, input SHA-256 hashes,
toolchain locations, per-paper status, timestamps and PDF SHA-256 hashes.

The workflow additionally pushes an independent, run-specific branch:

    artifacts/papers-pc08-(run-id)-a(attempt)

It commits the build manifest, logs and compiled PDFs, and updates
the repository's original manuscript PDF paths **only for successful
compilations**, on that results branch. It does not push PDFs to main
or merge any branch automatically. The Actions artifact is retained
90 days; the branch preserves build records afterward.

## Local PowerShell commands

From the repository root:

~~~powershell
conda activate trendestimation
python scripts/build_papers_pc08.py --list
python scripts/build_papers_pc08.py --paper all --dry-run
python scripts/build_papers_pc08.py --paper all --output-dir paper/builds/pc08/local001
~~~

The runner restriction is only enforced locally if you explicitly
supply --require-runner. Save local build outputs on a separate
results branch before pushing; never overwrite concurrent work.

## Validation boundary

The source-catalogue and safe dry-run tests are in
tests/test_pc08_paper_build.py. CI tests and workflow inspection do
not prove the actual PC08 MiKTeX/Perl environment can compile all
seven papers. The first successful complete workstation run and its
uploaded logs/manifest are the evidence required to make that claim.


## Part I dedicated PC08 workflows (2026-12-09)

The general seven-entrypoint workflow above remains manually dispatched and LaTeX-only. Part I has two scoped workflows: csda-part-I-experiment002-pc08.yml runs only the author-authorized Experiment002 on PCAG103A-08; csda-part-I-right-only-pc08.yml compiles the focused Part I manuscript from frozen experiment outputs and archives the PDF/log/font/layout evidence. Neither workflow reruns Experiment001 or modifies Part II, the advanced weighted manuscript or the library API.

Verified Part I build: Actions #48423311607, 13 pages, PDF SHA-256 196408832208f2e9038dd976ae24e8004d10d3ad9b37ba66d5834c70c024b646. Verified Experiment002: Actions #48423092653, seven tests passed, STIXGeneral embedded.


## Part I Experiment003 and source-matched build (2026-12-09)

The scoped workflow .github/workflows/csda-part-I-experiment003-pc08.yml runs only on experiment/csda-I-polynomial-forecast-x7. It executes the degree-matched polynomial continuation experiment, runs eight numerical/output tests, checks STIXGeneral in the figure, compiles Part I, verifies the hard body-column margin and embedded STIX fonts, and publishes all outputs/PDF/logs to an immutable results branch. Successful run: [#48430380052](https://github.com/heri-espino/trendestimation/actions/runs/48430380052). Result branch: results/csda-I-experiment003-pc08-48430380052-a1. The source branch contains the archived outputs and PDF; the build is 13 pages, SHA-256 2fdc5e746c4734f1027ce9cee1e64445ac9f24c1c2b8c41f765c193e2ff618a0.


## Final CSDA Part I build after abstract correction (2026-12-09)

The final 13-page Part I PDF was compiled on PCAG103A-08 from frozen Experiment003 outputs, without rerunning the experiment, in [Actions #48433185260](https://github.com/heri-espino/trendestimation/actions/runs/48433185260). Source commit: `a772875ccd5a9353abad5fc1c1eb682d50067fdd`. Result archive: `results/csda-I-right-only-pc08-48433185260-a1`. PDF SHA-256: `338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615`. The build verified the column margin and embedded STIXGeneral/STIXMath fonts. Experiment003 itself was generated separately in [Actions #48431175153](https://github.com/heri-espino/trendestimation/actions/runs/48431175153); eight numerical/output tests passed.


## CSDA Part I author-declaration and AI-method disclosure build (2026-12-09)

The end-matter uses the Elsevier headings for CRediT, Funding, Declaration of competing interest, Data availability, and the generative-AI declaration. Because historical project records document AI-assisted development of selected reproducibility notebooks, numerical benchmark scripts and tests, a corresponding disclosure was added to `sections/focused_spectral.tex` as well as the end-matter statement. The model versions for those historical coding interactions were not consistently retained and are identified as such.

PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13 pages, 502,987 bytes, PDF SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral/STIXMath are embedded and the hard column-margin check passed. The immutable PDF/log/font/PDF-info archive is `results/csda-I-right-only-pc08-48438932637-a1`. No experiments or figure renderers were run. Funding, CRediT roles and competing-interest content remain pending confirmation by both authors.