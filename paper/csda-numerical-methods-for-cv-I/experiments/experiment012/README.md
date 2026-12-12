# Experiment012 — naïve dense trace versus spectral smoothness inversion

**Status: completed PC08 publication extension; the initial Linux pilot below remains preliminary.** Separate branch from the existing Part I manuscript; no prior data, manuscript or library changes. The next official benchmark should run on PC08 with a tighter matched bracket and a banded selected-inverse competitor.

## Design

Use d=3, n=64,128,256,512, 100 targets j/101, j=1,...,100. Three timing repeats, one BLAS thread, alternate method order. Compare dense scipy.linalg.inv plus trace (precompute Gram) with scipy.linalg.svdvals plus expit (precompute positive spectrum). Brent in log-penalty coordinates, xtol=1e-12, rtol=1e-14. Both methods use the same conservative analytical bracket, based on ||D||<=2^d and a repeated cumulative-sum right inverse with norm <=n^d. Time preparation and all 100 attempted targets, including error handling and self-check. Spectral recheck outside timing; the spectral calculation is a numerical reference, not an independent exact-arithmetic certificate. Root return does not itself certify accuracy.

## Local pilot findings

Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, OpenBLAS 0.3.30, Linux x86_64, one thread. See pilot_timings.csv (all 24 runs, rounded to 6 decimal places in milliseconds). Median total milliseconds:

| n | Dense | Spectral | Returned roots per dense repeat | Spectral returned roots |
|---:|---:|---:|---:|---:|
|64|106.771718|8.107371|100|100|
|128|376.009323|8.585569|98|100|
|256|1911.333425|13.574457|100|100|
|512|12229.078674|36.782523|93|100|

Dense maximum absolute recovery errors against the spectral reference by n: 1.2021716955e-11, 1.4604477627e-9, 1.7883339254e-9, 1.6715965279e-9. Spectral maxima: 2.8976820943e-14, 1.6653345369e-14, 2.8810287489e-14, 1.8762769116e-14. The dense method fails identically across repeats: n=128, targets j=96,97 (sign bracket failure); n=512, j=9,15,37,38,49,78,86 (singular matrix exception). No returned-root failures for spectral. Dense ill-conditioning warnings occurred at extreme bracket endpoints; the common wide bracket is a confound, so do not describe these incomplete dense runtimes as complete-search speedups. The full per-target local pilot archive is supplied separately in the chat; this repository stores raw repetition timings and reproducible code.

## Reproduce and next steps

From repo root: conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment012/run.py

Use a fresh output location/copy if needed; the script refuses to overwrite an existing outputs directory. The numerical loop reproduces the pilot; elapsed times vary by host. Before any publication comparison, benchmark dense and banded selected inversion and spectral values under a common tighter bracket (report separately any shared preparation), record explicit accuracy gates, all failures, runtime and memory. Also consider a separate naïve full-smoother CV/GCV backend at the common Experiment010 penalties. Do not merge, rerun previous experiments, or modify the manuscript without author authorization.

## Publication extension

`publication.py` runs a new five-backend matched comparison (120 searches) using the Experiment010 design, with an additional paired dense/spectral inverse-map comparison. This is a new experiment, not an overwrite of Experiment010 or Experiment011. The dense score/fit backend uses explicit scipy.linalg.inv, H@y, diagonal/trace. Retain the original 2e-6 parity and selected-index checks; banded strict cutoff 1e-7. Shared spectral brackets are charged separately; each inverse map attempts all targets and checks recovered smoothness against the retained spectrum (absolute tolerance 1e-8). The local pilot remains historical. Run on PC08, output directory `publication/` must not already exist. The new main manuscript uses the generated tables and vector figures; do not publish or merge until the build and results are verified.

## Completed PC08 extension

Run [48930036678](https://github.com/heri-espino/trendestimation/actions/runs/48930036678) succeeded. Exact source `d1ae72d2f859188e49df094d1fee7523b9613601`; original results and compiled PDF archive `5413258a42c832435b1d893a16a28a95f451868c`. See `publication/manifest.json` and `publication/findings.tex`. The original pilot and all publication output files are preserved. The unrelated linear forecasting study originally submitted as Experiment012 is now Experiment013.
