# Spectral and structured algorithms for smoothness-indexed PLS selection

Independent theoretical manuscript, not submitted. Restored from the author-supplied 20-page unified manuscript (matching Git source at 6ec125ad955b549e135db12218ca8166d6f4b790, original main.tex blob b572204ca1f9a6388f2e281a6b81593e9d12be88). Only this numerical paper is revised. The Gaussian paper, unified paper and Springer manuscript remain unchanged.

## Scope
- Full deterministic PLS, difference-order interpretation, polynomial nullspace, direct SVD and Gram equivalence, shift-free reconstruction, normalized S and inverse, exact CV/GCV/AICc/residual BIC.
- Full structured algorithm comparison, selected-inverse recurrences, two landscape tables (method costs and reference provenance), amortized work and memory, stability and workload policy, fixed third-order worked example.
- New explicit derivations: concavity and inverse brackets, deletion identity, residual/trace reductions, interior score derivatives, four workload cases. These algebraic developments require coauthor review. No experiments, timing, implementation benchmark or Gaussian likelihood/precision section. Retained historic audits in provenance/ refer to the ORIGINAL unified manuscript, not the scope of this article. Existing prior numerical manuscript and figures are preserved in Git history (publication commit 6ec125ad955b549e135db12218ca8166d6f4b790) and original archives; not evidence in this theory paper.
- Existing bibliography files and CAS template retained verbatim.

## Build
From this directory: pdflatex -interaction=nonstopmode -halt-on-error main.tex; bibtex main; repeat pdflatex three times. Run python verify_layout.py main.log and python rotate_landscape_tables.py main.pdf (pypdf), then the latter with --check. ZIP includes modular sections, bibliographies, template and icons, PDF and logs. No experimental or numerical runner invoked; PC08 is used only for typesetting and packaging. Review rendered pages, source and declarations before submission.


## CV nonconvexity and algorithm addendum
The current revision retains all original non-Gaussian theory,
the third-order matrix example, cost and provenance tables, and restores
the former code-and-figure teaching format using a four-point CV
counterexample (not a Gaussian example). It adds the complete retained-SVD
pseudocode, exact nonconvexity of CV and CV-RMSE in S, rational
stationarity, Sturm signs and the certified unique minimum of the
counterexample. The general polynomial theorem is about exact arithmetic,
not a practical universal optimizer or a proof that every series is
nonconvex/multimodal. Brent and quasi-Newton are future refinement paths.

Before compiling, run `python figures/cv_nonconvex/render.py` from this directory.
Requires NumPy, SciPy, Matplotlib; uses Python's exact Fraction arithmetic
for the Sturm certificate. The renderer independently checks spectral CV
against direct deletion solves and the rational formula. The figure and
CSV/JSON outputs are illustrative, not a new benchmark experiment.
The build ZIP contains only this new figure directory, not legacy
empirical graphics tracked for historical continuity.

## Noisy-sine illustration
Run `python figures/cv_noisy_sine/render.py` after the four-point renderer. The fixed n=64, d=3, mu=0, seed=32, noise SD=0.4 series illustrates two local minima. The analytic log-penalty derivative is scanned on [-25,35] and its three sign-changing roots refined with Brent; direct deletion verifies the stationary scores. The figure, exact generated observations, profile, stationary points and metadata are included in the ZIP. The lower detected minimum is not an exact global certificate. The seed was selected to illustrate multimodality, not to estimate its prevalence. No benchmarks rerun.

## Algebra-first editorial revision
Main text now has six sections: introduction, foundations, criteria and general curvature, computational methods and amortization, one noisy-sine illustration, discussion. The exact four-point witness and Sturm certificate, third-order matrices, numerical workload examples, supplementary algorithm tables and provenance are in appendices. The earlier four-point code and plot remain source assets, not duplicated in print. Run `python figures/cv_noisy_sine/verify_library_example.py` with repository src on PYTHONPATH after rendering; this executes the exact listing included using lstinputlisting. Library CV returns MSE and the listing takes the square root. Retained source history: 7c631dd383db1bfe8323142a90b5a73ae31fbed6.

## Selector comparison addendum
Section 3 includes the exact CV–GCV gap and known-variance SURE; Section 5 compares CV, GCV, residual AICc/BIC, SURE and the realized oracle on the existing sine example. Run `python figures/selector_comparison/render.py` to verify the archived table and render the comparison. The renderer checks the same frozen realization and stores the selected fits and profile. No new benchmark or general risk ranking. BIC interpolation is a limit, not a finite optimum. SURE and oracle have additional information.

## Spectral lineage clarification
The existing introduction now gives the Demmler–Reinsch (1975) sampled-value spline penalty, Biessy (2026, Sec. 6.4) discrete Gram eigendecomposition and direct reduced SVD of D, with the common shrinkage law. It distinguishes the exact full Gram basis from optional rank truncation; no claim of first SVD, first exact CV or new shrinkage law. Model and algorithm paragraphs cross-reference this progression. No computations, figures, library changes or new benchmarks.

## Weighted formulation
Main theory assumes fixed positive diagonal W and factors L=D W^{-1/2}. Dense SPD extension preserves the estimator and trace but not original-coordinate LOOCV or fixed bandwidth. All prior illustrative numerical values use W=I and remain unchanged. Tests/test_weighted_pls_identities.py (under tests/) checks fit, trace, RSS, weighted deletion, scale invariance and dense SPD distinction against direct systems. No library API or empirical benchmark changes.

## Smoothness-first and right-sided spectral revision
The estimator is defined at the requested s in [0,1], with lambda(s)=Lambda_{n,d,W}(s), including the constrained s=1 endpoint. All positive right singular vectors and values suffice, with b=(V^T L^T 1)/rho. The reference projection may be numerically sensitive; two-sided fallback remains admissible. DGESVD JOBU=N JOBVT=S is the right-only option; the existing library listing is not a right-only backend benchmark. Retained factor storage savings are not a measured setup-time speedup. New deterministic algebra tests verify weighted fits and endpoints. Prior figures, results and other manuscripts remain frozen.

## Nonuniform weighted sine illustration
Section 5 now reuses the exact frozen observations and compares unit and nonuniform positive weights (first half 1.6, second half 0.4). Run `python figures/weighted_sine/render.py` to generate the table, figure, fits, profiles and verification JSON. Direct deletion checks all finite selected fits; endpoint limits are analytic. Weights are illustrative preferences, not the true homoscedastic noise precision. No library changes or timing benchmarks.

## Factorization-target rationale and figures
The paper now explains why SVD(D) does not generally diagonalize weighted fidelity, why the right singular spectrum of L is the generalized spectrum, and why the direct rectangular SVD avoids explicit Gram formation and penalty-dependent spectral recovery. Both Gram routes and generalized eigensolvers remain exact alternatives. Conditional perturbation bounds and weight-dependent conditioning are stated without a universal speed claim. Run `python figures/spectral_targets/render.py` on the archived weighted-sine data to reproduce the three-panel figure, eigenvalue and smoothness CSVs, coupling matrix and verification record. No timing study or library changes.

## Archived rolling-origin illustration (superseded in the manuscript)
The previous draft considered a fixed rolling-window example: 288 observations, six cycles of period 48, seed 32, window 96, d=3, unit weights, mu=0, horizons 1/4/8. Run `python figures/forecasting/render.py`. Validation origins 96..184 and test origins 192..280; 201 smoothness levels; no future observation in a fit. Compare horizon-specific rolling CV, per-window LOOCV/GCV/AICc, persistence, known-period seasonal naive and harmonic OLS. Preserve predictions, profiles, metrics and figure. The period-informed baselines are deliberately strong. No timing study or general forecast superiority claim.

## Fixed-smoothness forecast continuation
The manuscript now uses all 288 observed sine-wave values (six cycles, seed 32) to select ordinary LOOCV smoothness once on a 201-point grid, then extrapolates eight points with the same selected parameter. Run `python figures/fixed_forecast/render.py`. No test forecast or horizon-specific tuning. The previous rolling-origin files are archived unchanged.


## Forecast model-configuration sensitivity
The final illustration treats normalized smoothness s as a continuous regularization hyperparameter selected by historical LOOCV within each fixed (d, mu, W) configuration. It compares d=1,2,3; nonzero reference means scaled to a common 0.15 direct contribution at horizon 8; a zero-reference third-order baseline; and identity versus known heteroskedastic inverse-variance weights. The same 288 observations are used throughout; no future values or forecast-error scores are generated. Reproduce with `python figures/forecast_model_sensitivity/render.py`. The renderer verifies the spectral fit against direct normal equations, selected deletion identities and the extended zero-fidelity normal system. Raw-unit CV is shown separately from the weighted criterion.
