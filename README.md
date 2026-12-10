**Banded partial-runtime publication revision completed (2026-12-10):** PCAG103A-08 (runner ID 21) workflow [#48673884822](https://github.com/heri-espino/trendestimation/actions/runs/48673884822) succeeded from source commit 157d276ffd8d3e635df2ab46e630891e57674b92. Immutable source-matched outputs are on results/csda-I-publication-n512-pc08-48673884822-a1 (archive commit 95e67766d0a8f3aa36fdb4b60b1c4bd36f1caea7). The main PDF is 16 pages, 615,824 bytes, SHA-256 5561B9562D2C106237ADAFFBD96F944D7ABA3E49409BBDF973346544E192564A; the 7-page Supplement is 180,306 bytes, SHA-256 806D800D8C7A4435DC579D6488681875CD3D4EB121EE1BB58EE716EE6D62FEB7. STIX fonts are embedded, no unresolved citations/references remain, and both hard column-margin checks pass. A pre-existing 123.627 pt overfull box at the main title block (maketitle, line 81) remains; no body paragraph exceeds the 0.5 pt threshold.

The publication range remains n=64,128,256,512. All Banded partial times are now retained with asterisks in the 40- and 1000-candidate timing tables and figures; the violin/box plot includes the 40-grid partial observations. The Supplement reports every failed run's elapsed time, failure index, completed candidate count and KKT backward error. Experiment007 replayed only the 12 publication-scope failed 40-grid Banded cases because Experiment005's original exception records did not retain elapsed time. These are instrumented replay times, not original Experiment005 wall times. Experiment006's 1000-grid elapsed-to-failure values are taken directly from its frozen raw records. No full experiment was rerun and no tolerance was changed.

40-grid median Banded partial times (ms): n=256 CV 57.36, GCV 41.62; n=512 CV 97.25, GCV 71.83. Corresponding first-score latencies (ms): 2.16, 1.81, 4.13, 3.39. The 40-grid KKT backward-error range is 1.318e-7 to 2.547e-7. Failures occur at candidate 40/40 for n=256 (39 completed) and 35/40 for n=512 (34 completed).

1000-grid median Banded partial times (ms): n=256 CV 1411.45, GCV 1044.35; n=512 CV 2447.09, GCV 1793.00. First-score latencies (ms): 2.21, 1.83, 4.24, 3.46. The KKT backward-error range is 1.009e-7 to 1.093e-7. Failures occur at candidates 984 or 986 for n=256 (983 or 985 completed) and candidate 857 for n=512 (856 completed). The unchanged KKT threshold is 1e-7.

The line-plot x axes now show only 64, 128, 256 and 512; asterisks appear on partial-search panels, not on first-score-only panels. The violin/box plot marks the partial Banded groups. The source branch PR #176 remains open and unmerged. Do not rerun Experiments005/006; Experiment007 is the targeted timing replay. Do not merge or submit without author authorization.

**Publication-scope rebuild completed (2026-12-10):** Source commit `f68420fa60421dacf7ad39ca3ca1e20273ccea7e`; PCAG103A-08 workflow [#48667606139](https://github.com/heri-espino/trendestimation/actions/runs/48667606139) succeeded. Immutable results archived on `results/csda-I-publication-n512-pc08-48667606139-a1`. Main manuscript: 15 pages, SHA-256 `7D0EBC0F9A74813615DC02A6455A12A7C9BDB3809B766F77E8C260DC27DE25F4`; Supplement: 6 pages, SHA-256 `96EF14BC94517BF5BD4D62F2059C02739CA16D9B12F2463FCD48A0BD417EBA85`. STIX fonts embedded; final logs have no unresolved citations/references; hard layout checks passed. The existing 123.6 pt overfull box at `\maketitle` and three empty Hyperref anchors are unchanged from the previous build and are not introduced by this scope revision. No numerical experiment was rerun. The full six-size raw records remain preserved; paper-facing figures and tables use only `n=64,128,256,512`. PR #176 remains open; do not merge without authorization.\n\n**Publication-scope revision (2026-12-10):** The author has restricted the current CSDA Part I paper and all timing figures/tables to $n=64,128,256,512$. Full Experiment005/006 raw records for $n=1024,2048$ remain preserved in the CSV archives and manifests but are excluded from the publication-facing comparisons. This is a render-only editorial update; no benchmark is rerun and no tolerance changes. On PCAG103A-08, the workflow verifies the frozen six-size archives, regenerates Experiment005/006 tables and timing figures from CSVs, checks output hashes and compiles the manuscript and Supplement. See experiments/experiment006/README.md and experiments/experiment006/render_publication.py. PR #176 remains open; do not merge without authorization.

**CSDA Part I author declarations, AI-assisted software disclosure, and source-matched build (2026-12-09):** `paper/csda-numerical-methods-for-cv-I/sections/focused_declarations.tex` uses Elsevier-style headings: `CRediT authorship contribution statement`, `Funding`, `Declaration of competing interest`, `Data availability`, and `Declaration of generative AI and AI-assisted technologies in the manuscript preparation process`. The AI declaration covers manuscript preparation and selected coding assistance; the corresponding Methods disclosure is in `sections/focused_spectral.tex`. Historical model versions for the coding interactions were not consistently retained, and that limitation is stated rather than guessed. PCAG103A-08 compile-only run [#48438932637](https://github.com/heri-espino/trendestimation/actions/runs/48438932637) succeeded from manuscript source commit `76d27e9e11a41b71813cf5d1b10f273e6bdc2edb`: 13-page PDF, 502,987 bytes, SHA-256 `b5bf981ab38091fd3a8228786167c3c455e026b853e87debb6878e364fed6581`. STIXGeneral and STIXMath are embedded; the column-margin check passed with no overfull body paragraphs above 0.5 pt; no unresolved references or citations were reported. PDF and diagnostics are preserved on `results/csda-I-right-only-pc08-48438932637-a1`. No experiment was rerun. Funding, individual CRediT roles, and competing-interest statements remain pending confirmation by both authors; do not submit until confirmed. Part II PR #169 remains separate and unchanged.

**CSDA Part I Experiment003 and final source-matched build (2026-12-09):** The seed-32 experiment uses polynomial degree p=0,...,5 and PLS difference order q=p+1, with 64 training observations and seven held-out points ending at x≈6.981 (display axis x=7). PCAG103A-08 run #48431175153 generated the actual-data AwesomeFigures dashboard (observations as dots and continuous degree-matched continuations) and passed eight numerical/output tests; experiment source SHA 349949bd8418a92f30760a3d6ebbf674ae831543, results archive results/csda-I-experiment003-pc08-48431175153-a1. The corrected abstract was compiled separately from frozen experiment outputs on PCAG103A-08 in run #48433185260: 13 pages, embedded STIXGeneral/STIXMath, PDF SHA-256 338233513aecdbad46f4cebeda2f581cac5e99fc4dc1941f70a9954dd5db9615, source SHA a772875ccd5a9353abad5fc1c1eb682d50067fdd, build archive results/csda-I-right-only-pc08-48433185260-a1. CV selects p=5 at s=1; p=3 has the lowest seven-step held-out signal RMSE 0.0596 in this single realization. Forecast errors remain evaluation-only. PR #171 was merged into main as c51f268afee2f8813d37e6bfdad1c872f337d0fd. Experiment001/002 and the separate weighted Part II remain unchanged.

**CSDA Part I source-matched release (2026-12-09):** The compact manuscript *Spectral Methods for Smoothing Parameter Selection in Penalized Least Squares* is compiled as a 13-page PDF on PCAG103A-08 ([build #48423311607](https://github.com/heri-espino/trendestimation/actions/runs/48423311607), SHA-256 `196408832208f2e9038dd976ae24e8004d10d3ad9b37ba66d5834c70c024b646`). Experiment002 adds d=5 and a 17-step held-out extrapolation to x=8 while preserving Experiment001 ([run #48423092653](https://github.com/heri-espino/trendestimation/actions/runs/48423092653)). See [latest manuscript index](paper/LATEST_PAPERS.md), [Part I reproducibility](paper/csda-numerical-methods-for-cv-I/REPRODUCIBILITY.md), and [split provenance](paper/CSDA_NUMERICAL_SPLIT.md). PR #170 was merged into main as f0af7be; Part II PR #169 remains open and separate.

# trendestimation

**CV refinement extension (2026-12-09):** See [notes/cv_refinement_methods.md](notes/cv_refinement_methods.md) for optional CV-only Newton, secant, bisection, Brent and L-BFGS-B methods, unchanged defaults and test instructions. No new benchmark or global-optimality claim.


**Latest compiled research papers:** [Springer empirical selection, unified CSDA theory, CSDA Part I smoothing-parameter selection and third-order PLS/NGSIM manuscripts](paper/LATEST_PAPERS.md) (source TeX, PDFs, AwesomeFigures galleries and reproducibility records).


**Paper C research continuation (2026-11-05):**
[nonzero-reference jerk extrapolation notes](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_RESEARCH_HANDOFF.md)
and [the proposed ablation](paper/ngsim-jerk-case-study/notes/EXTRAPOLATION_ABLATION_PLAN.md)
document a potential applied contribution, not a proven novelty or
new measured result. Existing NGSIM data and article outputs are
unchanged; PLS itself remains a historical smoother, not a
built-in forecast model.


**Session continuation (2026-11-04): read [SESSION_HANDOFF.md](paper/SESSION_HANDOFF.md) first.** It records the four-paper split, approved 29-case scope, current PRs, Windows missing-file diagnosis, exact results-worktree commands, and pending measurements. The next author action is the small 16-series/16-worker GCV pilot; the Windows campaign is not yet measured.

## Current author decision — focused Experiment011 (November 4, 2026)

Keep the original 21-case Experiment011 protocol and add only targeted
CV/GCV comparisons at **d=4** for **n=256, 1024, 2048, 4096**:
two pilot cases at n=256 and six confirm-stage cases at larger n,
**29 cases in total**. The n1024 confirm cells explicitly permit
a 750-million-work-unit cap so SVD can be compared with banded Cholesky
on the full M=100, R=3 grid; n2048/4096 use the feasible banded
backend only. All larger cases require the existing opt-in
`--allow-confirm`. No older run, criterion, or historical result
is overwritten.

An **optional throughput-only** `campaign.py parallel-series`
mode runs independent small series (n<=256, M<=1000) in spawned
processes, up to 32 workers, each with one BLAS thread. It writes
`runs_parallel/` with per-series checkpoints and real wall times.
It deliberately **does not replace** the serial shared-cache
single/multiple-series latency benchmark. The author's 32 logical
processors are a capacity ceiling, not proof that 32 workers
will run faster than 8 or 16. The old 252,000-cell factorial is
retained only as an archival index, **not** a new study mandate.


[![CI](https://github.com/trendestimation/trendestimation/actions/workflows/ci.yml/badge.svg)](https://github.com/trendestimation/trendestimation/actions/workflows/ci.yml)


## Publication and active research workstreams

Four distinct manuscripts are coordinated by
[the authoritative publication map](paper/PUBLICATION_MAP.md):
CSDA A (spectral and numerical reliability),
CSDA B (mathematical computational complexity, open PR #109),
Springer Computational Statistics
([canonical manuscript](paper/main.tex): implemented algorithms and
**measured complete-criterion runtime**), and a separate
[real NGSIM jerk application](paper/ngsim-jerk-case-study/).

Springer's staged follow-up is
[Experiment011](paper/benchmarks/experiment011/README.md). Its
[29 focused, predeclared test cases](paper/benchmarks/experiment011/cases.json),
independent validator, one-block launcher, Windows instructions,
agent assignments and release ledger are preserved in the repo.
The hosted smoke is a software-validation check, not the user's
Windows hardware evidence; the new multi-criterion VM study is
still pending. Read
[Springer agent instructions](paper/SPRINGER_AGENT_BRIEF.md) and
[Springer readiness](paper/SPRINGER_READINESS.md) before making changes.
Do not merge the open Experiment010 PR stack or duplicate the
theoretical CSDA B contribution to obtain a Springer result.


**Candidate v0.1.0a0** — a Python library for finite-difference penalized
least-squares (PLS) trend estimation. Both distribution and import names are
`trendestimation`.

The library implements **published trend-smoothing methods**, not the experimental
forecast-optimal smoothing algorithms under development in separate research.
The canonical project repository is [trendestimation/trendestimation](https://github.com/trendestimation/trendestimation).

## Capabilities

- Integer differencing orders `0 <= d < n`; very high orders may be ill-conditioned.
- Zero, fixed nonzero, and Guerrero (2007) observed-difference plug-in reference means (`mu="data"`).
- Alternative full-trend reconstruction backends (SVD, dense symmetric eigendecomposition,
  and banded Cholesky) with matched reproducible benchmarks via
  `PreparedPLSSolver` / `fit_penalized`. Their **fit-only default is now full
  spectral SVD with shift-free reconstruction** for a unified numerical
  formulation; banded Cholesky remains selectable explicitly for fitting
  workloads where dense spectral setup is too costly. CV/GCV/AICc/BIC/MLE
  selection, EDF, and normalized smoothness continue to use spectral methods.
- Reusable SVD-based solver, exact infinite-penalty limit, both smoothness
  indices (normalized and Guerrero's original), and conditional EDF.
- Smoothness-first fitting with `fit_smoothness(y, smoothness=0.86, order=2)`
  or `TrendSmoother.fit_smoothness(...)`, which hides the internal lambda
  inversion without changing the classical PLS estimator. The existing
  lambda API remains supported for compatibility.
- Optional parameter search in either penalty **lambda** (existing default)
  or bounded, normalized **smoothness S in [0, 1]**. Classical CV supports
  analytical derivative refinement in both coordinates; other criteria
  use a grid. This is a reparameterization, not a new score.
- Classical **in-sample** CV, GCV, AICc, and BIC smoothing-parameter
  selection for a **fixed numeric** reference mean, as studied by Cortés-Toto,
  Guerrero, and Reyes (2017).
- Gaussian **marginal maximum likelihood** (MLE), with observation variance
  profiled out and unpenalized trend coordinates removed (REML-style).
  Accepts a fixed numeric mean or observed-difference plug-in mu="data".
  This is a marginal statistical likelihood, not minimization of the PLS
  objective over lambda; it relies on Gaussian variance-component assumptions.
- Gaussian variance-component estimates at a selected positive penalty:
  observation-noise and latent *d*-th-difference variance (plus standard
  deviations). Their model ratio equals lambda. These are profile-likelihood
  estimates, not raw residual MSE or the variance of the full latent trend.
- Reproducible synthetic linear/nonlinear examples and optional Matplotlib plots.
- Fixed-smoothness conditional historical-trend extrapolation with three transparent
  rules and six blue-and-white visualization helpers (not validated forecasts).

**Not included:** forecast-optimal smoothing, statistically calibrated forecast intervals,
horizon-specific/rolling
time-series cross-validation (TSCV), dynamic local-minimum tracking, Sturm
methods for forecast losses, or prototype estimation of forecast-optimal means.

For mu="data", the library sets mu = mean(D_d @ y): the arithmetic mean
of the observed d-th differences, not the raw mean of y unless d=0.
The standard CV/GCV/AICc/BIC formulas require fixed numeric mu; CV is
not an exact leave-one-out refit of this plug-in mean. The Gaussian MLE
criterion permits mu="data", but then conditions on the empirical plug-in
rather than performing joint maximum likelihood over mu and lambda.
Reported effective degrees of freedom likewise condition on mu.


## Elsevier CSDA working manuscript (research draft)

A separate source, reproducible archival-data figure generator, and compiled
Elsevier-format PDF are maintained under
[`paper/csda-spectral-smoothness/`](paper/csda-spectral-smoothness/).
Its working title is *A spectral framework for smoothness-indexed penalized
least-squares trend estimation: numerical reliability and criterion selection*.
This manuscript documents the order-1-through-6 Experiment004 pilot,
85-decimal-digit numerical reference, shift-free SVD, and the mathematical
interpolation-boundary limitation of the RSS-based BIC formula. It treats
restricted BIC at S>=0.10 and S>=0.05 as sensitivity analyses, not a repaired
criterion; the pilot does not establish universal RMSE or runtime rankings.
The older Springer working manuscripts are retained unchanged.

**Default-policy note:** full SVD is selected for mathematical unity and observed
accuracy at high order and high smoothness, not because it is universally the
fastest method. The API still supports explicit `method="cholesky"` and
`method="eigh"` for comparative research.

## Additional structured and iterative fit-only solvers (Experiment005)

The existing \`cholesky\` backend is genuinely **banded Cholesky**. Additional
explicit fit-only methods are \`banded_lu\` (general banded LU), \`sparse_lu\`
(SciPy SuperLU), \`sparse_cholesky\` (optional SuiteSparse CHOLMOD through
scikit-sparse), and \`pcg\` (matrix-free conjugate gradient with \`fft\`,
\`dst\`, \`jacobi\` or \`none\` preconditioning). The generic SciPy sparse
solver is *not* CHOLMOD. CHOLMOD is never silently replaced by LU.

For example:

\`\`\`python
from trendestimation import PreparedPLSSolver
model = PreparedPLSSolver(1000, order=2, method="pcg",
                          preconditioner="fft", cg_rtol=1e-9)
trend = model.fit(observed_y, lambda_=100.0, mu="data")
print(model.cg_iterations, model.cg_relative_residual)

# Reuse a factor across multiple series with the identical n,d,lambda:
sparse = PreparedPLSSolver(1000, 2, method="sparse_lu", factor_cache=True)
trend1 = sparse.fit(observed_y, lambda_=100., mu=0.0)
trend2 = sparse.fit(second_y, lambda_=100., mu=0.15)
print(sparse.cached_factor_count)
\`\`\`

PCG must converge to the requested numerical tolerance or raises an error.
FFT/DST preconditioners impose *surrogate* boundary conditions; their
iteration count is not guaranteed small, particularly for extreme penalties.
The full spectral SVD remains the default for fit-only methods and is
required by the current normalized S, EDF and selection machinery.
These additions do not automatically calculate CV, GCV, BIC or MLE.

See [Experiment005](paper/benchmarks/experiment005/README.md) for the
manual paired large-series benchmark, failure reporting and memory/initial
setup accounting. **No unmeasured speedup is claimed.**

## Installation

Python 3.10 or newer. From the root of a checkout:

```bash
python -m pip install -e .
```

For plotting, testing, documentation, and package checks:

```bash
python -m pip install -e '.[dev,docs,plot]'
```

You may alternatively use `python -m pip install -r requirements.txt`
or `python -m pip install -r requirements-dev.txt`. For Conda:

```bash
conda env create -f environment.yml
conda activate trendestimation
```

This is a **source-installation** workflow; the package is not represented
as published on PyPI.

## Example

```python
import numpy as np
from trendestimation import TrendSmoother, select_lambda, plot_trend

y = 0.03 * np.arange(100) + np.random.default_rng(42).normal(0, 0.25, 100)
solver = TrendSmoother(len(y), order=2)
choice = select_lambda(solver, y, criterion="gcv", mu=0.0)
# Same GCV criterion, but search a normalized smoothness grid:
choice_s = select_lambda(
    solver, y, criterion="gcv", mu=0.0,
    search_space="smoothness",
)
print("selected smoothness:", choice_s.smoothness)
print("corresponding lambda:", choice_s.lambda_)
fit = solver.fit(y, lambda_=choice.lambda_, mu=0.0)
print("lambda:", choice.lambda_)
print("smoothness:", choice.smoothness)
print("conditional EDF:", fit.edf_conditional)
plot_trend(y, fit)

# Guerrero's original n-denominator smoothness:
original_smoothness = solver.smoothness(choice.lambda_, normalized=False)
same_lambda = solver.lambda_for_smoothness(
    original_smoothness, normalized=False,
)
print("Original smoothness:", original_smoothness)

# Gaussian marginal maximum likelihood, numeric or plug-in mean:
ml = select_lambda(solver, y, criterion="mle", mu="data")
ml_fit = solver.fit(y, lambda_=ml.lambda_, mu="data")
print("MLE lambda:", ml.lambda_, "plug-in mu:", ml_fit.mu)

# Both Gaussian variance components at the selected penalty:
from trendestimation import estimate_variance_components
variances = estimate_variance_components(
    solver, y, lambda_=ml.lambda_, mu="data",
)
print("Noise variance:", variances.observation_variance)
print("Latent difference variance:", variances.difference_variance)
```

## Fixed-smoothness trend extrapolation and plots

The package provides a deliberately simple conditional extrapolation of an
**estimated historical trend**. It is not a model selected for forecasting accuracy.

```python
import numpy as np
from trendestimation import forecast_trend, plot_forecast, plot_forecast_dashboard

history = np.arange(100) * .04 + np.random.default_rng(7).normal(0, .3, 100)
result = forecast_trend(history, horizon=12, smoothness=.8, window=20)
print(result.lambda_, result.smoothness, result.forecast)
plot_forecast(result)
figure = plot_forecast_dashboard(result)
figure.savefig("trend-dashboard.png", dpi=160)
```

Other plots compare smoothing targets, forecast extrapolation assumptions, the
penalty/smoothness curve and in-sample residual diagnostics. Generate six
reproducible synthetic PNGs **manually** with:

```bash
python examples/forecast_gallery.py --output-dir build/forecast-gallery
```

See [forecasting and visualization documentation](docs/forecasting.rst).
The future region is a visual demarcation, not a prediction interval.
An 80% normalized smoothness level **does not imply 80% accuracy**.

## Reproducible notebook gallery

The [thirteen research Jupyter notebook tutorials](docs/gallery.rst) cover trend fitting,
finite-difference matrices, CV/GCV/AICc/BIC, fixed and plug-in difference means, Gaussian MLE and Guerrero smoothness,
published-style simulations, spectral diagnostics, numerical benchmarks, and
illustrative economic, actuarial, and engineering use cases. The notebooks use
seeded synthetic data; they are not evidence of future forecasting accuracy.

The [full trend-forecast pipeline](docs/notebooks/10-forecast-pipeline.ipynb)
combines smoothness 0.8, an optional numeric CSV, plotting the observed
points, multiple extrapolation assumptions, six visualization functions,
and genuine chronological holdout MAE/RMSE against a naive baseline.

Run notebook examples and record timings using:

```bash
python scripts/run_notebooks.py --list
python scripts/run_notebooks.py --fast --only 10-forecast-pipeline --fail-fast
python scripts/run_notebooks.py --fast --fail-fast
```

To write executed notebook output for the documentation build, explicitly pass
`--in-place`. Timing logs and machine metadata are saved under
`build/notebook-runs/`; illustrative electricity costs require explicit
watts and tariff inputs in MXN/kWh. The GitHub Pages workflow is manual and
does not automatically deploy on pushes.

## Statistical and numerical scope

For the order-`d` forward difference operator `D_d`, the fitted
trend is a minimizer of

$$
\|y-\tau\|_2^2 + \lambda\|D_d\tau-\mu\mathbf{1}\|_2^2.
$$

The reusable full SVD costs `O(n^3)` preprocessing time and `O(n^2)` memory.
Once the observations are projected, spectral traces and GCV/AICc/BIC
scores require `O(n)` per candidate parameter; full trend reconstruction
and ordinary CV leverage scoring cost `O(n^2)` each. Specialized banded
solvers can be faster for long time series or single fits; no universal
speed advantage is claimed.

The Gaussian MLE criterion uses covariance eigenvalues
sigma^2 * (1 + 1/(lambda*delta_j)) on the n-d positive-penalty coordinates
(delta_j > 0), profiles sigma^2 and minimizes twice negative profiled
marginal log-likelihood (up to constants). The nullspace is treated as an
unpenalized nuisance component. lambda=0 is excluded as an improper
infinite-variance prior; lambda=infinity is evaluated exactly. Near-degenerate
constant or polynomial data may not identify a finite likelihood optimum.
This is inspired by Gaussian marginal-likelihood smoothing discussed by
Biessy (2026), Section 5.3, with an additional profiled-variance step.

Only equally spaced one-dimensional observations are supported. Smoothing
the full series is not an out-of-sample forecast evaluation.

## Formal solver benchmark study

A publication-oriented, *manual* matched benchmark of SVD, symmetric
`eigh` and banded Cholesky saves **all raw times**, numerical parity,
CPU/BLAS metadata, seed-level bootstrap confidence intervals, two-sided
paired sign-flip p-values and Holm adjustments for primary comparisons.
The outputs include LaTeX tables, Markdown interpretation and SVG/PNG/PDF
figures for future paper and Marp integration. No presentation branch is
modified.

```bash
python -m pip install -e . threadpoolctl matplotlib
python benchmarks/formal_solver_study.py --preset quick --seeds 20 --repeats 5 --threads 1 --output-dir paper/benchmarks/solver_study_runs/pilot-01
python benchmarks/analyze_formal_solver_study.py --input-dir paper/benchmarks/solver_study_runs/pilot-01 --bootstrap 10000 --permutations 50000
```

Alternatively run the [manual formal benchmark workflow](.github/workflows/formal-solver-study.yml), optionally archiving its evidence permanently to a dedicated results-only Git branch. See [the statistical protocol](docs/benchmark_statistical_protocol.rst) before interpreting p-values; timing blocks are *not* independent samples.


## Publish generated research outputs to the repository

After running the benchmarks and statistical analysis on your own machine,
publish the **actual local evidence**, optional manuscript PDF and generated
Marp figures without staging unrelated files. In Windows PowerShell:

~~~powershell
git switch main
git pull --ff-only origin main
python scripts/publish_generated_outputs.py
python scripts/publish_generated_outputs.py --publish
~~~

The first command is a preview; the second creates a separate
results-only branch, commits allowlisted outputs with SHA-256 provenance,
and pushes it to GitHub. If GitHub CLI is configured it also creates
a pull request; otherwise it prints a direct link. Ignored outputs
under build/solver-study are automatically copied to a publishable
study-run directory. No source code or Marp presentation branch is changed.

For details and safety restrictions, see
[Publishing research outputs](docs/publishing-research-outputs.md).

## Future projects (not part of the library API)

- [Smoothness-integrated trend comparison](future_projects/smoothness_integrated_trend_comparison/README.md): a separate, exploratory two-column LaTeX research note on global and rolling Hilbert-space trend distances, fixed or nonzero difference drift, level/shape decomposition, and a proposed change-point extension. **Not yet implemented or validated.**

## Development

```bash
python -m pytest -q
python -m ruff check src tests benchmarks
TRENDESTIMATION_DOCS_EXECUTION=off python -m sphinx -b html -W docs build/site
python -m build
python -m twine check dist/*
```

Lint and unit tests run automatically in lightweight CI. Package builds and
documentation validation require manual triggering; publication to PyPI and
deployment of documentation are **not** automated. Run the numerical
benchmark manually via `python benchmarks/compare_banded.py`.

See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md),
[LICENSE](LICENSE), and [CITATION.cff](CITATION.cff).

## Author and affiliation

**Heriberto Espino-Montelongo**  
Universidad de las Américas Puebla (UDLAP)  
ORCID: [0009-0009-1230-2931](https://orcid.org/0009-0009-1230-2931)

The affiliation identifies the author's institution and does not imply
institutional ownership or endorsement.

## Methodological references

1. Guerrero, V. M. (2007). *Time series smoothing by penalized least squares*.
   *Statistics & Probability Letters*, 77, 1225–1234.
2. Cortés-Toto, D., Guerrero, V. M., and Reyes, H. J. (2017).
   *Trend smoothness achieved by penalized least squares with the smoothing
   parameter chosen by optimality criteria*. *Communications in Statistics –
   Simulation and Computation*, 46(2), 1492–1507.
   [DOI 10.1080/03610918.2015.1005236](https://doi.org/10.1080/03610918.2015.1005236).
3. Weinert, H. L. (2007). *Efficient computation for Whittaker–Henderson
   smoothing*. *Computational Statistics & Data Analysis*, 52, 959–974.

The MIT license applies to the **original software and project-authored
documentation**, not to third-party scientific papers or figures.


## Measured solver choices by task

For a **known lambda** and trend-only output, use the banded-Cholesky
default; for **parameter selection or spectral diagnostics**, use the SVD
selector (unchanged):

```python
from trendestimation import fit_penalized, TrendSmoother, select_lambda

trend_only = fit_penalized(y, lambda_=30, order=2, mu=0.15)
solver = TrendSmoother(len(y), order=2)
choice = select_lambda(solver, y, criterion="gcv", mu=0.15)
diagnostics = solver.fit(y, lambda_=choice.lambda_, mu=0.15)
```

Our [GCV grid/reuse benchmark](docs/grid_reuse_selection.rst) uses six
solvers, matched normalized-S/log-penalty candidate budgets, fixed
nonzero mu, multiple difference orders and repeated independent series.
Banded Cholesky often wins full-trend sweeps, while SVD was fastest for
GCV selection in the recorded reference cases. Results and
[executed charts](docs/notebooks/13-grid-search-repeated-solvers-orders.ipynb)
are specific to a declared hosted-Linux environment; no universal
ranking or faster uniform-S search is claimed.


## Archived computational paper: completed bounded study

The separate Elsevier computational-costs research paper is preserved at
[paper/csda-computational-costs/main.pdf](paper/csda-computational-costs/main.pdf)
with [LaTeX sources](paper/csda-computational-costs/main.tex),
[immutable observed-result ledger](paper/csda-computational-costs/OBSERVED_RESULTS_SNAPSHOT.md),
and [research chronology](paper/csda-computational-costs/PROJECT_HISTORY.md).
It reports an evidence-limited ten-policy experiment (450 method–case
attempts and 5,570 successful corrected-source raw timings),
not the unexecuted full factorial or a deployed fastest-method selector.
The research source and original figures remain versioned; author
approval is required before journal submission.
