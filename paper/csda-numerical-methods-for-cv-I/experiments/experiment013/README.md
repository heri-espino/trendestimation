# Experiment013 — paired linear-trend extrapolation

## Purpose and design
Complement Experiment011 with Cortés-Toto, Guerrero and Reyes (2017), Eq. (23), DOI 10.1080/03610918.2015.1005236. The source uses 4t/N for t=1,...,N; this adaptation uses f(x)=4x on x=i/127, i=0,...,127, matching Experiment011's grid. Same NumPy seed 32, independent Gaussian errors with sigma=.5, no seasonality, mu=0, 89 training/39 future, eight-point endpoint-anchored degree d-1 polynomial, d=1,...,6, CV and GCV, log-penalty [-25,35] with 6001 candidates, sampled local refinement and analytic endpoint limits. Independent reduced scipy.linalg.svd with gesvd implements the same spectral formulas as Experiment011; not a rerun of the frozen beta experiment. Future perturbation invariance checked for all twelve fits. No global certification.

## Results
The local execution (Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8, one BLAS thread) selects d=2, s=1 for both criteria. Historical signal RMSE 0.06070011398869518; future RMSE 0.16454965295566015. Training-only OLS baseline agrees to rounding: 0.060700113988695854, 0.16454965295556473. Both historical and future signal RMSE are smallest at d=2 for both criteria in this realization. Higher degrees magnify endpoint estimation error. This does not establish consistent order recovery or general forecast superiority. Compare frozen Experiment011, where both criteria select d=6 but d=1 has lowest realized future error.

## Reproduction
From repository root: `python paper/csda-numerical-methods-for-cv-I/experiments/experiment013/run.py`. Dependencies numpy, scipy, matplotlib, threadpoolctl. Run in fresh copy without outputs/manifest.json. The committed reference CSV is a transcription of the local full-precision numerical summary; generated outputs include all fitted/predicted series, OLS baseline, PDF/PNG/SVG, findings and SHA-256 manifest. The full local output bundle has not been transferred through the text-only connector; reproduce and archive generated outputs before incorporating candidate.tex into the paper. The current main.pdf, previous experiments, and main branch remain untouched. Panel (a) clips visually to [-1,6]; panel (c) uses log scale; numerical scores are unclipped. No PC08 build or merge has been performed.

## Next
Verify generated series against the paired Experiment011 noise and reproduce on PC08. Archive vector figure and raw series; integrate candidate.tex and compile main only if author approves. For population claims, use preregistered multiple seeds rather than interpreting this illustration as a general risk ranking.

## Final-figure revision
Author requested replacement of the final beta-mixture forecast figure (not the earlier CV-minima illustration). Reproduce on PC08, run `python paper/csda-numerical-methods-for-cv-I/experiments/experiment013/verify.py` to verify reference results, paired noise and OLS equivalence. Preserve all previous experiments; compile main only. The local summary above is historical until the new build completes.
