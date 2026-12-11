# Experiment008 — 100-candidate grid and CV optimizer comparison

Experiment008 is a new, separately archived experiment. It does not overwrite or rerun Experiments005–007.

It contains (1) a matched 100-candidate penalty-grid comparison across two-sided SVD, right-only SVD, Gram eigendecomposition and banded Cholesky with selected inversion; and (2) a CV-only comparison of the existing grid, Brent, safeguarded Newton, safeguarded secant, bisection and L-BFGS-B methods in both log-penalty and normalized-smoothness coordinates.

## Frozen design

- Beta-mixture signal and Gaussian noise SD 0.5 from Experiment005.
- Difference order $d=3$ from the frozen Experiment005 pilot.
- $n=64,128,256,512,1024,2048$; seeds 101, 102, 103.
- Fixed reference mean $\mu=0$; one BLAS thread; rotated method order.
- CV and GCV for the four-backend grid; CV only for derivative-based refiners.
- 100 logarithmically spaced finite penalties with the same endpoints as Experiments005/006.
- Frozen Experiment006 SVD scores are a 1,000-point diagnostic reference, not a global certificate.
- Banded KKT backward-error tolerance remains $10^{-7}$.

The publication range is $n=64,128,256,512$; all six sizes remain archived.

## Why 100 candidates?

The 40- and 1,000-point archives remain unchanged. The 1,000-point workload planned ten times as many evaluations as a 100-point grid. Its spectral searches completed in the publication range, but Banded selected inversion encountered KKT backward-error failures near the upper penalty range. This does not imply that a 100-point grid will remove those failures: the endpoints are unchanged, so Experiment008 tests that directly.

The 100-point grid is the proposed publication workload. Its score difference from the frozen 1,000-point SVD grid is measured explicitly.

## Optimizer comparison

The library already implements and tests Brent root refinement, safeguarded Newton, safeguarded secant, bisection and L-BFGS-B. Newton uses analytical first and second CV derivatives; L-BFGS-B uses the analytical gradient. Experiment008 benchmarks each in both $\lambda$ and normalized smoothness $S$ coordinates.

The Banded selected-inverse backend is benchmarked on the 100-point grid. It is not silently combined with Newton: the existing analytical CV derivatives use the retained spectral SVD basis. A banded derivative optimizer would require a separate derivative and conditioning study.

## Reproduction on PCAG103A-08

~~~powershell
$env:PYTHONPATH = "src"
conda run -n trendestimation python -m pytest tests/test_cv_derivative_optimizer.py tests/test_cv_refinement_methods.py tests/test_smoothness_search_space.py tests/test_csda_i_experiment008.py -q
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment008/run.py
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment008/render_publication.py --write
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment008/render_publication.py --check
~~~

The runner verifies frozen Experiment005/006 checksums, checkpoints grid CSVs after each sample size, and preserves raw timing, candidate, optimizer, figure, table and manifest outputs.

## Interpretation limits

The 1,000-point grid is not a global certificate. CV is nonconvex; a finite scan and local refinements can miss narrow features. Candidate-evaluation counts are unique cached penalties, not optimizer iteration counts. Failed Banded checks remain visible; tolerances are not relaxed. Runtime rankings are implementation-, workload- and hardware-specific.
