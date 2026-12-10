# Experiment004 — compact matched CV/GCV backend comparison

Author-authorized editorial revision; four geometries (64,2), (256,2), (256,3), (1024,2), three independent seeds 101–103, 40 identical positive penalties logspace(-2,3,40), mu=0. Fresh preparation, full CV or GCV vector, discrete argmin, selected fit. Both spectral methods use exactly the same scoring kernel; the banded path uses the existing Experiment006 BandedTrace (Python selected-inverse recurrence). No inverse-mapping, endpoints or refinement timed. One BLAS thread; rotate method order by seed. No claim of optimized Cholesky vs optimized SVD or general timing ranking. Check all scores and the selected fit against the SVD and spot-check all methods against explicit deletion at n=12. Record failures and exclude only failed parity runs from medians; retain all records. Three observations per cell are descriptive, not inferential. No changes to library API or Experiment001–003.

Run at repo root:
```powershell
$env:PYTHONPATH=(Join-Path $pwd 'src')
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment004/run.py
```

Outputs: raw CSV, all candidate scores CSV, numerical validation JSON, environment/hash manifest, generated LaTeX timing table and findings. The PC08 workflow archives the source-matched PDF, supplement and results on a new results branch. Never overwrite the frozen illustrations; no manuscript submission until author declarations confirmed.

## Frozen timing visualization
From the repository root, run `conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/render_timing_figure.py`. It verifies the raw CSV SHA-256 against the experiment manifest, checks the 24 groups of three matched observations, and writes PDF/SVG/PNG and a separate figure manifest under `timing_figure/`. It never reruns the benchmark or modifies its frozen outputs. KDEs are computed in log-runtime and clipped to the observed range; points and box statistics describe the actual small samples.
