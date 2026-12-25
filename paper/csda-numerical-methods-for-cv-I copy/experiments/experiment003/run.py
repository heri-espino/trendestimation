"""Experiment003: degree-matched extrapolation on x in [0, 7].

The displayed polynomial degree p is distinct from PLS difference order q=p+1.
At maximum smoothness (mu=0), ker(D_q) is the polynomial space of degree
at most p. The finite-penalty CV-selected trend is not generally a polynomial;
its continuation is an endpoint-anchored local polynomial of degree p.
Experiment001 and Experiment002 are read-only.
"""
from __future__ import annotations

from pathlib import Path
import csv
import hashlib
import json
import os
import platform

import numpy as np
import scipy
from scipy.optimize import minimize_scalar
from scipy.special import expit

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from cycler import cycler
import awesomefigures as af

from trendestimation import TrendSmoother

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
BASELINE = PAPER / "experiments" / "experiment002" / "outputs"
OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

N, HORIZON, WINDOW = 64, 7, 8
SIGMA, MU, SEED, X_MAX = 0.4, 0.0, 32, 7.0
DX = 2.0 * np.pi / (N - 1)
DEGREES = tuple(range(6))
CRITERIA = ("CV", "GCV", "AICc", "BIC_local", "SURE", "Oracle")
GRID = np.linspace(-25.0, 35.0, 6001)

X = np.arange(N + HORIZON, dtype=float) * DX
TRUE = np.sin(X)
Y = TRUE + SIGMA * np.random.default_rng(SEED).normal(size=N + HORIZON)
Y_TRAIN, TRUE_TRAIN = Y[:N].copy(), TRUE[:N].copy()
X0 = float(X[N - 1])


def rmse(a, b):
    return float(np.sqrt(np.mean(np.square(np.asarray(a) - np.asarray(b)))))


def write_csv(name, header, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def finite_or_string(value):
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return "inf" if value > 0 else "-inf"
    return value


def evaluate_local_polynomial(anchor, coefficients, steps, window=WINDOW):
    steps = np.asarray(steps, dtype=float)
    u = steps / (window - 1)
    values = np.full_like(u, float(anchor), dtype=float)
    for j, coefficient in enumerate(coefficients, start=1):
        values += float(coefficient) * u**j
    return values


def local_polynomial_continuation(fit, degree, horizon=HORIZON, window=WINDOW):
    """Fit a degree-p polynomial to the final window, anchored at fit[-1].

    The local coordinate u is measured in units of (window - 1) sample steps.
    The intercept is fixed at the final fitted trend value, so p=0 is exactly
    constant and each higher-degree continuation is continuous at the origin.
    """
    fit = np.asarray(fit, dtype=float)
    if not 0 <= degree < window <= len(fit):
        raise ValueError("Require 0 <= degree < window <= len(fit).")
    anchor = float(fit[-1])
    u = np.arange(-(window - 1), 1, dtype=float) / (window - 1)
    if degree == 0:
        coefficients = np.empty(0, dtype=float)
    else:
        design = np.column_stack([u**j for j in range(1, degree + 1)])
        target = fit[-window:] - anchor
        coefficients, _, rank, _ = np.linalg.lstsq(design, target, rcond=None)
        if rank != degree:
            raise ArithmeticError(f"Local polynomial design is rank deficient for p={degree}.")
    future_steps = np.arange(1, horizon + 1, dtype=float)
    future = evaluate_local_polynomial(anchor, coefficients, future_steps, window)
    return future, np.asarray(coefficients, dtype=float)


# Preserve the original stochastic realization and its first seven holdout
# points exactly. No earlier experiment is rerun or overwritten.
with (BASELINE / "series.csv").open(newline="", encoding="utf-8") as stream:
    old_series = list(csv.DictReader(stream))
assert len(old_series) >= N + HORIZON
for key, expected in (("x", X), ("signal", TRUE), ("observation", Y)):
    np.testing.assert_allclose(
        [float(row[key]) for row in old_series[:N + HORIZON]],
        expected, rtol=0, atol=1e-12,
        err_msg=f"Experiment002 prefix mismatch in {key}",
    )
assert [row["partition"] for row in old_series[:N]] == ["train"] * N
assert [row["partition"] for row in old_series[N:N + HORIZON]] == ["held_out"] * HORIZON

all_rows, profile_rows, candidate_rows = [], [], []
paths, predictions, max_smoothness_fits = {}, {}, {}
for degree in DEGREES:
    difference_order = degree + 1
    solver = TrendSmoother(N, order=difference_order)
    r = N - difference_order
    rho = np.asarray(solver.eigenvalues[:r], dtype=float)
    V = np.asarray(solver.eigenvectors[:, :r], dtype=float)
    z = V.T @ Y_TRAIN
    basis_squares = V**2
    log_rho = np.log(rho)

    # At s=1, the constrained fit lies in ker(D_q), the polynomial
    # space of degree at most p=q-1 because mu=0.
    limit_fit = np.asarray(solver.fit(Y_TRAIN, lambda_=float("inf"), mu=MU).trend)
    np.testing.assert_allclose(
        np.diff(limit_fit, n=difference_order), 0.0, rtol=0, atol=2e-8,
        err_msg=f"Maximum-smoothness fit is not degree <= {degree}",
    )
    max_smoothness_fits[degree] = limit_fit

    def stats(log_lambda):
        if np.isneginf(log_lambda):
            weights = np.zeros(r)
            cv_weights = rho.copy()  # analytic lambda -> 0+ limit
        elif np.isposinf(log_lambda):
            weights = np.ones(r)
            cv_weights = weights
        else:
            weights = expit(float(log_lambda) + log_rho)
            cv_weights = weights

        residual_coordinates = weights * z
        rss = float(np.dot(residual_coordinates, residual_coordinates))
        effective_penalized_df = float(weights.sum())
        edf = float(N - effective_penalized_df)
        cv_residual = V @ (cv_weights * z)
        cv_leverage_complement = basis_squares @ cv_weights
        cv = float(np.mean((cv_residual / cv_leverage_complement) ** 2))
        gcv = float(N * np.sum((cv_weights * z) ** 2) / np.sum(cv_weights) ** 2)
        log_rss = np.log(rss / N) if rss > 0 else -np.inf
        aicc = (
            float(log_rss + (2.0 * edf + 1.0) / (effective_penalized_df - 2.0))
            if effective_penalized_df > 2.0 else np.inf
        )
        bic = float(log_rss + edf * np.log(N) / N)
        sure = float(rss / N + 2.0 * SIGMA**2 * edf / N - SIGMA**2)
        fitted = Y_TRAIN - V @ residual_coordinates
        oracle = float(np.mean((fitted - TRUE_TRAIN) ** 2))
        smoothness = float(effective_penalized_df / r)
        return np.array([cv, gcv, aicc, bic, sure, oracle, smoothness, edf])

    grid_values = np.asarray([stats(t) for t in GRID])
    for log_lambda, values in zip(GRID, grid_values):
        profile_rows.append([
            degree, difference_order, float(log_lambda), float(values[6]),
            *map(float, values[:6]), float(values[7]),
        ])

    def penalty_from_log(log_lambda):
        if np.isneginf(log_lambda):
            return 0.0
        if np.isposinf(log_lambda):
            return float("inf")
        return float(np.exp(log_lambda))

    def record(log_lambda, criterion, criterion_index, status):
        values = stats(log_lambda)
        penalty = penalty_from_log(log_lambda)
        fit = np.asarray(solver.fit(Y_TRAIN, lambda_=penalty, mu=MU).trend, dtype=float)
        if np.isneginf(log_lambda):
            weights = np.zeros(r)
        elif np.isposinf(log_lambda):
            weights = np.ones(r)
        else:
            weights = expit(float(log_lambda) + log_rho)
        np.testing.assert_allclose(
            fit, Y_TRAIN - V @ (weights * z), rtol=1e-7, atol=1e-8,
            err_msg=f"Spectral/library fit mismatch for p={degree}",
        )
        forecast, coefficients = local_polynomial_continuation(fit, degree)
        endpoint_step = (X_MAX - X0) / DX
        endpoint_x7 = float(evaluate_local_polynomial(
            fit[-1], coefficients, np.array([endpoint_step])
        )[0])
        coefficient_norm = float(np.linalg.norm(coefficients))
        row = {
            "degree": degree,
            "difference_order": difference_order,
            "criterion": criterion,
            "status": status,
            "smoothness": float(values[6]),
            "penalty": penalty,
            "objective": float(values[criterion_index]),
            "edf": float(values[7]),
            "cv_rmse": float(np.sqrt(values[0])),
            "trend_rmse": rmse(fit, TRUE_TRAIN),
            "forecast_signal_rmse": rmse(forecast, TRUE[N:N + HORIZON]),
            "forecast_observation_rmse": rmse(forecast, Y[N:N + HORIZON]),
            "forecast_anchor": float(fit[-1]),
            "forecast_endpoint_x7": endpoint_x7,
            "forecast_coefficient_norm": coefficient_norm,
        }
        for j in range(1, 6):
            row[f"coefficient_{j}"] = float(coefficients[j - 1]) if j <= degree else 0.0
        paths[(degree, criterion)] = np.r_[fit, forecast]
        predictions[(degree, criterion)] = {
            "fit": fit, "forecast": forecast, "coefficients": coefficients,
            "solver": solver, "difference_order": difference_order,
        }
        return row

    for k, criterion in enumerate(CRITERIA):
        values = grid_values[:, k]
        local_indices = np.flatnonzero(
            (values[1:-1] < values[:-2]) & (values[1:-1] < values[2:])
        ) + 1
        refined = [
            float(minimize_scalar(
                lambda t: stats(t)[k],
                bounds=(GRID[i - 1], GRID[i + 1]),
                method="bounded",
                options={"xatol": 1e-12},
            ).x)
            for i in local_indices
        ]
        for log_lambda in refined:
            candidate_rows.append([
                degree, difference_order, criterion, log_lambda,
                *map(float, stats(log_lambda)),
            ])
        if criterion == "BIC_local":
            if not refined:
                continue
            best = min(refined, key=lambda t: stats(t)[k])
            status = "interior_local_not_global"
        else:
            candidates = [
                -np.inf, *refined, float(GRID[np.argmin(values)]), np.inf,
            ]
            best = min(candidates, key=lambda t: stats(t)[k])
            status = (
                "right_limit" if np.isneginf(best)
                else "infinite_penalty" if np.isposinf(best)
                else "best_detected"
            )
        all_rows.append(record(best, criterion, k, status))

    # Residual BIC has an unattained interpolation infimum; retain it
    # separately from any interior stationary minimum.
    all_rows.append(record(-np.inf, "BIC_limit", 3, "unattained_infimum"))

per_degree_cv = [
    next(row for row in all_rows if row["degree"] == p and row["criterion"] == "CV")
    for p in DEGREES
]
joint = {
    criterion: min(
        (row for row in all_rows if row["criterion"] == criterion),
        key=lambda row: (row["objective"], row["degree"]),
    )
    for criterion in CRITERIA
    if any(row["criterion"] == criterion for row in all_rows)
}

partition = ["train"] * N + ["held_out"] * HORIZON
write_csv(
    "series.csv", ["x", "signal", "observation", "partition"],
    zip(X, TRUE, Y, partition),
)
write_csv(
    "profiles.csv",
    ["polynomial_degree", "difference_order", "log_lambda", "smoothness",
     "CV", "GCV", "AICc", "BIC_local", "SURE", "Oracle", "edf"],
    profile_rows,
)
selection_header = list(all_rows[0].keys())
write_csv("all_order_selections.csv", selection_header, [
    [finite_or_string(row[key]) for key in selection_header] for row in all_rows
])
write_csv(
    "refined_candidates.csv",
    ["polynomial_degree", "difference_order", "criterion", "log_lambda",
     "CV", "GCV", "AICc", "BIC", "SURE", "Oracle", "smoothness", "edf"],
    candidate_rows,
)
path_items = list(paths.items())
path_header = ["x", "signal", "observation", "partition"] + [
    f"p{degree}_{criterion}" for (degree, criterion), _ in path_items
]
write_csv(
    "fits_forecasts.csv", path_header,
    zip(X, TRUE, Y, partition, *[values for _, values in path_items]),
)
write_csv(
    "max_smoothness_fits.csv",
    ["x", "signal", "observation"] + [f"p{p}_limit" for p in DEGREES],
    zip(X[:N], TRUE_TRAIN, Y_TRAIN, *[max_smoothness_fits[p] for p in DEGREES]),
)
coefficient_header = [
    "polynomial_degree", "difference_order", "smoothness", "penalty",
    "forecast_anchor", "forecast_endpoint_x7", "forecast_signal_rmse",
    "forecast_observation_rmse", "coefficient_norm",
    *[f"c{j}" for j in range(1, 6)],
]
write_csv(
    "forecast_coefficients.csv", coefficient_header,
    [[row[key] for key in (
        "degree", "difference_order", "smoothness", "penalty",
        "forecast_anchor", "forecast_endpoint_x7", "forecast_signal_rmse",
        "forecast_observation_rmse", "forecast_coefficient_norm",
        *[f"coefficient_{j}" for j in range(1, 6)],
    )] for row in per_degree_cv],
)

# Generate the plotted curves from actual library fits and polynomial
# continuation coefficients, not hand-drawn approximations.
af.set_style("elegante", palette="okabe-ito", font="STIXGeneral",
             use_tex=False, rasterize=False)
font = font_manager.findfont("STIXGeneral", fallback_to_default=False)
plt.rcParams.update({
    "font.family": "STIXGeneral", "mathtext.fontset": "stix",
    "font.size": 8.5, "axes.titlesize": 10, "axes.labelsize": 9,
    "legend.fontsize": 7, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white", "axes.facecolor": "white",
})
palette = af.color_palette("okabe-ito", as_hex=True)
colors = [palette[i] for i in (0, 2, 4, 5, 6, 1)]
plt.rcParams["axes.prop_cycle"] = cycler(color=palette)
plt.rcParams["lines.marker"] = ""
plt.rcParams["lines.linestyle"] = "-"

forecast_x = np.linspace(X0, X_MAX, 400)
forecast_steps = (forecast_x - X0) / DX
true_grid_x = np.linspace(0.0, X_MAX, 800)
true_grid_y = np.sin(true_grid_x)

fig, axes = plt.subplots(2, 2, figsize=(7.15, 5.65), layout="constrained")
a, b, c, e = axes.flat
for ax in (a, b):
    ax.axvspan(X0, X_MAX, color="#8a8a8a", alpha=0.065, zorder=0)
    ax.axvline(X0, color="#555555", ls=":", lw=0.9, alpha=0.8, zorder=1)
    ax.plot(true_grid_x, true_grid_y, color="#202020", lw=1.55,
            linestyle="-", marker=None, label="Generating signal", zorder=2)
b.scatter(X[N:], Y[N:], s=17, color="#555f6b", alpha=0.48,
          edgecolors="none", marker="o", label="Held-out observations", zorder=3)
a.scatter(X[:N], Y_TRAIN, s=13, color="#8b929a", alpha=0.58,
          edgecolors="none", marker="o", label="Training observations", zorder=3)
a.scatter(X[N:], Y[N:], s=14, color="#555f6b", alpha=0.42,
          edgecolors="none", marker="o", label="Held-out observations", zorder=3)

for p, row, color in zip(DEGREES, per_degree_cv, colors):
    prediction = predictions[(p, "CV")]
    fit = prediction["fit"]
    forecast_line = evaluate_local_polynomial(
        fit[-1], prediction["coefficients"], forecast_steps
    )
    label = f"$p={p}$"
    a.plot(X[:N], fit, color=color, lw=1.35, alpha=0.92,
           linestyle="-", marker=None, label=label, zorder=4)
    a.plot(forecast_x, forecast_line, color=color, lw=1.55, alpha=0.76,
           linestyle="-", marker=None, zorder=4)
    b.plot(forecast_x, forecast_line, color=color, lw=1.6, alpha=0.82,
           linestyle="-", marker=None, label=label, zorder=4)
    profile = np.asarray([
        profile_row for profile_row in profile_rows if int(profile_row[0]) == p
    ], dtype=float)
    c.plot(profile[:, 3], np.sqrt(profile[:, 4]), color=color,
           lw=1.45, alpha=0.88, linestyle="-", marker=None, label=label)

curve_columns = ["x", "generating_signal"] + [f"p{p}_cv_selected" for p in DEGREES]
curve_rows = []
for x_value in true_grid_x:
    fitted_values = []
    for p in DEGREES:
        pred = predictions[(p, "CV")]
        if x_value <= X0:
            fitted_values.append(float(np.interp(x_value, X[:N], pred["fit"])))
        else:
            step = (x_value - X0) / DX
            fitted_values.append(float(evaluate_local_polynomial(
                pred["fit"][-1], pred["coefficients"], np.array([step])
            )[0]))
    curve_rows.append([x_value, np.sin(x_value), *fitted_values])
write_csv("forecast_curve.csv", curve_columns, curve_rows)

a.set(title="(a) CV-selected trends and degree-matched extrapolation",
      xlabel="$x$", ylabel="Value", xlim=(0.0, X_MAX))
b.set(title="(b) Polynomial extrapolation (zoom)",
      xlabel="$x$", ylabel="Value", xlim=(X0 - 0.12, X_MAX))
c.set(title="(c) CV profiles by polynomial degree",
      xlabel="Normalized smoothness $S_q$", ylabel="CV RMSE", xlim=(0.0, 1.0))
e.set(title="(d) Trend recovery and 7-step forecast error",
      xlabel="Polynomial degree $p$", ylabel="RMSE")

all_a = [true_grid_y, Y_TRAIN, Y[N:]]
all_b = [np.sin(forecast_x), Y[N:]]
for p in DEGREES:
    pred = predictions[(p, "CV")]
    all_a.extend([pred["fit"], pred["forecast"]])
    all_b.append(pred["forecast"])
low_a = min(float(np.min(values)) for values in all_a)
high_a = max(float(np.max(values)) for values in all_a)
pad_a = max(0.08 * (high_a - low_a), 0.12)
a.set_ylim(low_a - pad_a, high_a + pad_a)
low_b = min(float(np.min(values)) for values in all_b)
high_b = max(float(np.max(values)) for values in all_b)
pad_b = max(0.10 * (high_b - low_b), 0.08)
b.set_ylim(low_b - pad_b, high_b + pad_b)

legend_handles = [
    Line2D([0], [0], color="#202020", lw=1.55, linestyle="-",
           label="Generating signal"),
    Line2D([0], [0], color="#8b929a", marker="o", linestyle="None",
           markersize=4, alpha=0.58, label="Training observations"),
    Line2D([0], [0], color="#555f6b", marker="o", linestyle="None",
           markersize=4, alpha=0.48, label="Held-out observations"),
]
legend_names = ("constant", "linear", "quadratic", "cubic", "quartic", "quintic")
legend_handles.extend(
    Line2D([0], [0], color=color, lw=1.55, linestyle="-",
           label=f"$p={p}$ ({legend_names[p]})")
    for p, color in zip(DEGREES, colors)
)
fig.legend(handles=legend_handles, ncol=4, frameon=False,
           loc="outside upper center", fontsize=6.7,
           columnspacing=1.0, handlelength=1.6, labelspacing=0.3)

offset = 0.19
e.bar(np.asarray(DEGREES) - offset,
      [row["trend_rmse"] for row in per_degree_cv],
      width=0.36, color=palette[4], alpha=0.82, label="Trend")
e.bar(np.asarray(DEGREES) + offset,
      [row["forecast_signal_rmse"] for row in per_degree_cv],
      width=0.36, color=palette[5], alpha=0.78, label="Forecast (7-step)")
e.set_xticks(DEGREES)
e.legend(frameon=False, loc="upper right")
for ax in axes.flat:
    ax.grid(alpha=0.14, linewidth=0.5)
    ax.set_axisbelow(True)
for extension in ("pdf", "svg", "png"):
    af.save_figure(fig, OUT / f"order_forecast.{extension}",
                   dpi=260 if extension == "png" else 160)
plt.close(fig)


def texnum(value, digits=3):
    value = float(value)
    if not np.isfinite(value):
        return r"$\infty$" if value > 0 else r"$-\infty$"
    if value == 0:
        return "$0$"
    if abs(value) < 0.001 or abs(value) >= 10000:
        mantissa, exponent = f"{value:.3e}".split("e")
        return "$" + mantissa + r"\times10^{" + str(int(exponent)) + "}$"
    return f"{value:.{digits}g}"


def table_row(label, row):
    values = [
        label, str(row["degree"]), str(row["difference_order"]),
        f'{row["smoothness"]:.4f}', texnum(row["penalty"]),
        f'{row["cv_rmse"]:.4f}', f'{row["trend_rmse"]:.4f}',
        f'{row["forecast_signal_rmse"]:.4f}',
        texnum(row["forecast_coefficient_norm"]),
    ]
    return " & ".join(values) + r"\\"


selector_labels = {
    "CV": "CV (joint)", "GCV": "GCV",
    "AICc": r"$\mathrm{AICc}_{\RSS}$",
    "BIC_local": r"$\mathrm{BIC}_{\RSS}$ (local)",
    "SURE": "SURE", "Oracle": "Training oracle",
}
table = [
    r"\begin{table*}[t]",
    r"\centering\scriptsize",
    r"\setlength{\tabcolsep}{3.1pt}",
    r"\caption{Joint polynomial-degree and smoothness illustration on the seed-32 noisy-sine realization. The displayed polynomial degree is $p$, and the PLS difference order is $q=p+1$. For $\mu=0$, the maximum-smoothness constraint $D_q\tau=0$ has polynomial nullspace of degree at most $p$. The CV-selected finite-penalty trend need not itself be a polynomial. Its forecast is an endpoint-anchored local polynomial of degree $p$, fitted to the final eight trend values. The 64 training observations are unchanged; seven future observations extend the evaluation to $x<7$, and the horizontal axis ends at $x=7$. Forecast RMSE is evaluation-only and is never used for selection. The final column reports the Euclidean norm of the scaled local polynomial coefficients; no coefficient regularization is applied. Residual BIC has an unattained interpolation infimum; its interior row is local only. SURE uses known noise variance, and the oracle uses the known training signal.}",
    r"\label{tab:selector-comparison}",
    r"\begin{tabular}{@{}lrrrrrrrr@{}}",
    r"\toprule",
    r"Selector & $p$ & $q$ & $S_q$ & $\lambda$ & CV RMSE & Trend RMSE & Forecast RMSE (7) & $\|c\|_2$\\",
    r"\midrule",
    r"\multicolumn{9}{l}{\emph{Conditional CV selection by polynomial degree}}\\",
    *[table_row("CV", row) for row in per_degree_cv],
    r"\midrule",
    r"\multicolumn{9}{l}{\emph{Joint selection across degree and smoothness}}\\",
    *[table_row(selector_labels[name], row) for name, row in joint.items()],
    r"\bottomrule",
    r"\end{tabular}",
    r"\end{table*}",
]
(OUT / "selection_table.tex").write_text("\n".join(table) + "\n", encoding="utf-8")

cv_winner = joint["CV"]
best_forecast = min(per_degree_cv, key=lambda row: row["forecast_signal_rmse"])
largest_coeff = max(per_degree_cv, key=lambda row: row["forecast_coefficient_norm"])
findings = (
    f"Joint CV selects polynomial degree $p={cv_winner['degree']}$ "
    f"(PLS difference order $q={cv_winner['difference_order']}$), "
    f"$S_q={cv_winner['smoothness']:.5f}$ and CV RMSE "
    f"{cv_winner['cv_rmse']:.4f}. The lowest seven-step held-out signal RMSE "
    f"among the six CV-selected continuations is "
    f"{best_forecast['forecast_signal_rmse']:.4f} at $p={best_forecast['degree']}$; "
    "this is an evaluation result, not a selection rule. "
    f"The largest scaled coefficient norm is "
    f"{largest_coeff['forecast_coefficient_norm']:.4g} at "
    f"$p={largest_coeff['degree']}$, with extrapolated value "
    f"{largest_coeff['forecast_endpoint_x7']:.4g} at $x=7$. "
    "Higher-degree continuation can amplify endpoint-fit errors; shrinkage or "
    "regularization of the local polynomial coefficients is a natural extension, "
    "but is not evaluated here. This single synthetic realization does not "
    "establish expected forecast risk or a general degree ranking.\n"
)
(OUT / "findings.tex").write_text(findings, encoding="utf-8")


def json_clean(value):
    if isinstance(value, dict):
        return {key: json_clean(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_clean(item) for item in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return finite_or_string(value)
    return value


files = sorted(
    path for path in OUT.iterdir()
    if path.is_file() and path.name not in ("manifest.json", "figure_fonts.txt", "figure_pdfinfo.txt")
)
manifest = {
    "experiment": "experiment003",
    "purpose": "degree-matched polynomial extrapolation on the noisy-sine realization, with x-axis ending at 7",
    "source_sha": os.getenv("GITHUB_SHA", "local"),
    "runner": os.getenv("RUNNER_NAME", "local"),
    "python": platform.python_version(),
    "numpy": np.__version__,
    "scipy": scipy.__version__,
    "matplotlib": matplotlib.__version__,
    "awesomefigures": getattr(af, "__version__", "unknown"),
    "font": Path(font).name,
    "seed": SEED,
    "n_train": N,
    "forecast_horizon": HORIZON,
    "x_origin": X0,
    "x_axis_max": X_MAX,
    "last_holdout_x": float(X[-1]),
    "window": WINDOW,
    "polynomial_degrees": list(DEGREES),
    "pls_difference_orders": [p + 1 for p in DEGREES],
    "grid": [-25.0, 35.0, 6001],
    "mu": MU,
    "noise_sd": SIGMA,
    "forecast_method": "endpoint_anchored_local_polynomial",
    "forecast_coordinate": "u = sample_step / (window - 1)",
    "coefficient_regularization": "none",
    "prefix_check": "training series and first seven holdout points match Experiment002 exactly",
    "conditional_cv": per_degree_cv,
    "joint": joint,
    "largest_coefficient_norm_degree": largest_coeff["degree"],
    "files_sha256": {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in files
    },
}
(OUT / "manifest.json").write_text(
    json.dumps(json_clean(manifest), indent=2, allow_nan=False) + "\n",
    encoding="utf-8",
)
print(json.dumps(json_clean({
    "conditional_cv": per_degree_cv,
    "joint": joint,
    "largest_coefficient_norm_degree": largest_coeff["degree"],
    "x_axis_max": X_MAX,
    "last_holdout_x": float(X[-1]),
}), indent=2, allow_nan=False))
