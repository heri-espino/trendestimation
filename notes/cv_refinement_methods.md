# Optional CV refinement solvers

The library now exposes CV-only methods brentq, newton, secant, bisect
(alias bisection), and lbfgsb in select_lambda. Existing auto, derivative,
grid, other criteria and explicit-grid semantics are retained. Both
lambda (log-penalty refinement) and normalized smoothness are supported.
Newton uses the exact log-penalty second derivative and the smoothness
chain rule; Newton/secant are bracket-safeguarded. Root methods use
bounded scalar minimization for sampled valleys without a usable
derivative bracket; L-BFGS-B uses a bounded local objective and analytic
gradient. Every evaluated candidate remains in the result cache. Failed
refinements do not establish convergence, and no finite grid guarantees
a global optimum. Actual CV at lambda=0 remains undefined (+inf).
No experiment, benchmark, journal or manuscript changes. Regression
tests: python -m pytest tests/test_cv_refinement_methods.py
tests/test_cv_derivative_optimizer.py tests/test_smoothness_search_space.py -q
(run on one line). Full CI runs on the PR; review before merge.
