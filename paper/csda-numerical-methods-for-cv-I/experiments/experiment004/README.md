# Experiment004 — compact matched CV/GCV backend comparison

Author-authorized editorial revision; four geometries (64,2), (256,2), (256,3), (1024,2), three independent seeds 101–103, 40 identical positive penalties logspace(-2,3,40), mu=0. Fresh preparation, full CV or GCV vector, discrete argmin, selected fit. Both spectral methods use exactly the same scoring kernel; the banded path uses the existing Experiment006 BandedTrace (Python selected-inverse recurrence). No inverse-mapping, endpoints or refinement timed. One BLAS thread; rotate method order by seed. No claim of optimized Cholesky vs optimized SVD or general timing ranking. Check all scores and the selected fit against the SVD and spot-check all methods against explicit deletion at n=12. Record failures and exclude only failed parity runs from medians; retain all records. Three observations per cell are descriptive, not inferential. No changes to library API or Experiment001–003.

Run at repo root:
```powershell
$env:PYTHONPATH=(Join-Path $pwd 'src')
conda run -n trendestimation python paper/csda-numerical-methods-for-cv-I/experiments/experiment004/run.py
```

Outputs: raw CSV, all candidate scores CSV, numerical validation JSON, environment/hash manifest, generated LaTeX timing table and findings. The PC08 workflow archives the source-matched PDF, supplement and results on a new results branch. Never overwrite the frozen illustrations; no manuscript submission until author declarations confirmed.
