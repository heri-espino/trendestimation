"""Experiment002: extend the frozen noisy-sine forecast to x=8 and add d=5.

Experiment001 is read only. The first eight held-out observations and the
64-observation training realization are asserted against its archived outputs.
This run adds nine further held-out samples.
"""
from __future__ import annotations
from pathlib import Path
import csv, hashlib, json, os, platform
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
from trendestimation import TrendSmoother, forecast_trend

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[1]
BASELINE = PAPER / "experiments" / "experiment001" / "outputs"
FROZEN_SERIES = PAPER / "figures" / "cv_noisy_sine" / "cv_series.csv"
OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
N, H_BASE, H_LONG, WINDOW = 64, 8, 17, 8
SIGMA, MU, SEED, X_MAX = 0.4, 0.0, 32, 8.0
DX = 2.0 * np.pi / (N - 1)
ORDERS = tuple(range(6))
NAMES = ("CV", "GCV", "AICc", "BIC_local", "SURE", "Oracle")
GRID = np.linspace(-25.0, 35.0, 6001)
X = np.arange(N + H_LONG, dtype=float) * DX
TRUE = np.sin(X)
Y = TRUE + SIGMA * np.random.default_rng(SEED).normal(size=N + H_LONG)
YH, TH = Y[:N].copy(), TRUE[:N].copy()
X0 = float(X[N - 1])

# Preserve the original experiment: training data and first eight held-out
# observations must match the archived Experiment001 outputs.
frozen = np.loadtxt(FROZEN_SERIES, delimiter=",", skiprows=1)
np.testing.assert_allclose(Y[:N], frozen[:, 2], rtol=0, atol=1e-12)
with (BASELINE / "series.csv").open(newline="", encoding="utf-8") as stream:
    old_series = list(csv.DictReader(stream))
assert len(old_series) == N + H_BASE
for key, expected in (("x", X), ("signal", TRUE), ("observation", Y)):
    np.testing.assert_allclose(
        [float(row[key]) for row in old_series],
        expected[:N + H_BASE], rtol=0, atol=1e-12
    )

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

all_rows, profile_rows, candidate_rows = [], [], []
paths, predictions, spectral_checks = {}, {}, {}

for d in ORDERS:
    solver = TrendSmoother(N, order=d)
    r = N - d
    rho = np.asarray(solver.eigenvalues[:r], dtype=float)
    V = np.asarray(solver.eigenvectors[:, :r], dtype=float)
    z, B = V.T @ YH, V**2
    log_rho = np.log(rho)

    def stats(t):
        if np.isneginf(t):
            w, v = np.zeros(r), rho.copy()
        elif np.isposinf(t):
            w, v = np.ones(r), np.ones(r)
        else:
            w = expit(float(t) + log_rho)
            v = w
        spectral_residual = V @ (w * z)
        rss = float(np.dot(w * z, w * z))
        L, nu = float(w.sum()), float(N - w.sum())
        cv = float(np.mean(((V @ (v * z)) / (B @ v)) ** 2))
        gcv = float(N * np.sum((v * z) ** 2) / (v.sum() ** 2))
        log_rss = np.log(rss / N) if rss > 0 else -np.inf
        aicc = float(log_rss + (2 * nu + 1) / (L - 2)) if L > 2 else np.inf
        bic = float(log_rss + nu * np.log(N) / N)
        sure = float(rss / N + 2 * SIGMA**2 * nu / N - SIGMA**2)
        oracle = float(np.mean((YH - spectral_residual - TH) ** 2))
        return np.array([cv, gcv, aicc, bic, sure, oracle, L / r, nu])

    grid_values = np.asarray([stats(t) for t in GRID])
    for t, values in zip(GRID, grid_values):
        profile_rows.append([d, float(t), float(values[6]), *map(float, values[:6])])

    def penalty_from_t(t):
        if np.isneginf(t):
            return 0.0
        if np.isposinf(t):
            return float("inf")
        return float(np.exp(t))

    def record(t, criterion, criterion_index, status):
        values = stats(t)
        lam = penalty_from_t(t)
        prediction = forecast_trend(
            YH, horizon=H_LONG, lambda_=lam, order=d, mu=MU,
            method="local_linear", window=WINDOW
        )
        fit = np.asarray(prediction.fit.trend, dtype=float)
        if np.isneginf(t):
            w = np.zeros(r)
        elif np.isposinf(t):
            w = np.ones(r)
        else:
            w = expit(float(t) + log_rho)
        np.testing.assert_allclose(fit, YH - V @ (w * z), rtol=1e-7, atol=1e-8)
        forecast8, forecast17 = prediction.forecast[:H_BASE], prediction.forecast
        row = {
            "order": d, "criterion": criterion, "status": status,
            "smoothness": float(values[6]), "penalty": lam,
            "objective": float(values[criterion_index]), "edf": float(values[7]),
            "cv_rmse": float(np.sqrt(values[0])), "trend_rmse": rmse(fit, TH),
            "forecast_signal_rmse_8": rmse(forecast8, TRUE[N:N + H_BASE]),
            "forecast_signal_rmse_17": rmse(forecast17, TRUE[N:N + H_LONG]),
            "forecast_observation_rmse_8": rmse(forecast8, Y[N:N + H_BASE]),
            "forecast_observation_rmse_17": rmse(forecast17, Y[N:N + H_LONG]),
            "forecast_anchor": float(fit[-1]), "forecast_slope": float(prediction.slope),
            "forecast_endpoint_x8": float(fit[-1] + prediction.slope * ((X_MAX - X0) / DX)),
            "forecast_endpoint_xlast": float(forecast17[-1]),
            "forecast_origin": X0, "forecast_horizon": H_LONG,
        }
        paths[(d, criterion)] = np.r_[fit, forecast17]
        predictions[(d, criterion)] = prediction
        return row

    for k, name in enumerate(NAMES):
        if d == 0 and k in (0, 1):
            all_rows.append(record(-np.inf, name, k, "flat_right_limit"))
            continue
        if d == 0 and name == "BIC_local":
            continue
        values = grid_values[:, k]
        local_indices = np.flatnonzero(
            (values[1:-1] < values[:-2]) & (values[1:-1] < values[2:])
        ) + 1
        refined = [
            float(minimize_scalar(
                lambda t: stats(t)[k], bounds=(GRID[i - 1], GRID[i + 1]),
                method="bounded", options={"xatol": 1e-12}
            ).x)
            for i in local_indices
        ]
        for t in refined:
            candidate_rows.append([d, name, t, *map(float, stats(t))])
        if name == "BIC_local":
            if not refined:
                continue
            best = min(refined, key=lambda t: stats(t)[k])
            status = "interior_local_not_global"
        else:
            candidates = [-np.inf, *refined, float(GRID[np.argmin(values)]), np.inf]
            best = min(candidates, key=lambda t: stats(t)[k])
            status = (
                "right_limit" if np.isneginf(best)
                else "infinite_penalty" if np.isposinf(best)
                else "best_detected"
            )
        all_rows.append(record(best, name, k, status))
    all_rows.append(record(-np.inf, "BIC_limit", 3, "unattained_infimum"))

per_order_cv = [
    next(row for row in all_rows if row["order"] == d and row["criterion"] == "CV")
    for d in ORDERS
]
joint = {
    name: min(
        (row for row in all_rows if row["criterion"] == name),
        key=lambda row: (row["objective"], row["order"])
    )
    for name in NAMES if any(row["criterion"] == name for row in all_rows)
}

# Regression checks: d=0,...,4 reproduce Experiment001 CV selections and
# first-eight forecasts. Experiment001 files remain read-only.
with (BASELINE / "all_order_selections.csv").open(newline="", encoding="utf-8") as stream:
    old_cv = {
        int(row["order"]): row for row in csv.DictReader(stream)
        if row["criterion"] == "CV"
    }
with (BASELINE / "fits_forecasts.csv").open(newline="", encoding="utf-8") as stream:
    old_fit_rows = list(csv.DictReader(stream))
assert len(old_fit_rows) == N + H_BASE
for row in per_order_cv[:5]:
    old = old_cv[row["order"]]
    for key in ("smoothness", "penalty", "cv_rmse", "trend_rmse"):
        np.testing.assert_allclose(
            float(row[key]), float(old[key]), rtol=2e-8, atol=2e-10,
            err_msg=f"Experiment001 parity failed for d={row['order']} {key}"
        )
    old_forecast = np.asarray([
        float(item[f"d{row['order']}_CV"]) for item in old_fit_rows[N:N + H_BASE]
    ])
    np.testing.assert_allclose(
        predictions[(row["order"], "CV")].forecast[:H_BASE],
        old_forecast, rtol=1e-7, atol=1e-8,
        err_msg=f"First-eight forecast parity failed for d={row['order']}"
    )
    spectral_checks[str(row["order"])] = "Experiment001 selection and first-eight forecast match"

partition = ["train"] * N + ["held_out"] * H_LONG
write_csv("series.csv", ["x", "signal", "observation", "partition"], zip(X, TRUE, Y, partition))
profile_header = ["order", "log_lambda", "smoothness", "CV", "GCV", "AICc", "BIC_local", "SURE", "Oracle"]
write_csv("profiles.csv", profile_header, profile_rows)
selection_header = list(all_rows[0].keys())
write_csv("all_order_selections.csv", selection_header, [
    [finite_or_string(row[key]) for key in selection_header] for row in all_rows
])
candidate_header = ["order", "criterion", "log_lambda", "CV", "GCV", "AICc", "BIC", "SURE", "Oracle", "smoothness", "edf"]
write_csv("refined_candidates.csv", candidate_header, candidate_rows)
path_items = list(paths.items())
path_header = ["x", "signal", "observation", "partition"] + [
    f"d{d}_{criterion}" for (d, criterion), _ in path_items
]
write_csv("fits_forecasts.csv", path_header,
          zip(X, TRUE, Y, partition, *[values for _, values in path_items]))
write_csv(
    "forecast_coefficients.csv",
    ["order", "smoothness", "penalty", "forecast_anchor", "forecast_slope",
     "forecast_endpoint_x8", "forecast_endpoint_xlast", "forecast_signal_rmse_8",
     "forecast_signal_rmse_17", "forecast_observation_rmse_8",
     "forecast_observation_rmse_17"],
    [[row[key] for key in (
        "order", "smoothness", "penalty", "forecast_anchor", "forecast_slope",
        "forecast_endpoint_x8", "forecast_endpoint_xlast", "forecast_signal_rmse_8",
        "forecast_signal_rmse_17", "forecast_observation_rmse_8",
        "forecast_observation_rmse_17"
    )] for row in per_order_cv]
)

# Publication figure: curves come from actual CV profiles, library fits,
# and library local-linear forecasts.
af.set_style("elegante", palette="okabe-ito", font="STIXGeneral", use_tex=False, rasterize=False)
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
a.axvspan(X0, X_MAX, color="#8a8a8a", alpha=0.065, zorder=0)
a.axvline(X0, color="#555555", ls=":", lw=0.9, alpha=0.8, zorder=1)
a.plot(true_grid_x, true_grid_y, color="#202020", lw=1.55, linestyle="-", marker="", label="Generating signal", zorder=2)
a.scatter(X[:N], YH, s=13, color="#8b929a", alpha=0.58, edgecolors="none",
          marker="o", label="Training observations", zorder=3)
a.scatter(X[N:], Y[N:], s=14, color="#555f6b", alpha=0.42, edgecolors="none",
          marker="o", label="Held-out observations", zorder=3)
b.axvspan(X0, X_MAX, color="#8a8a8a", alpha=0.065, zorder=0)
b.axvline(X0, color="#555555", ls=":", lw=0.9, alpha=0.8, zorder=1)
b.plot(true_grid_x, true_grid_y, color="#202020", lw=1.55, linestyle="-", marker=None, label="Generating signal", zorder=2)
b.scatter(X[N:], Y[N:], s=17, color="#555f6b", alpha=0.48, edgecolors="none",
          marker="o", label="Held-out observations", zorder=3)

for d, row, color in zip(ORDERS, per_order_cv, colors):
    prediction = predictions[(d, "CV")]
    fit = prediction.fit.trend
    forecast_line = fit[-1] + prediction.slope * forecast_steps
    label = f"$d={d}$"
    a.plot(X[:N], fit, color=color, lw=1.35, alpha=0.92, linestyle="-", marker=None, label=label, zorder=4)
    a.plot(forecast_x, forecast_line, color=color, lw=1.55, alpha=0.70, linestyle="-", marker=None, zorder=4)
    b.plot(forecast_x, forecast_line, color=color, lw=1.6, alpha=0.76, linestyle="-", marker=None, label=label, zorder=4)
    order_profile = np.asarray([p for p in profile_rows if int(p[0]) == d], dtype=float)
    c.plot(order_profile[:, 2], np.sqrt(order_profile[:, 3]),
           color=color, lw=1.45, alpha=0.88, linestyle="-", marker=None, label=label)

curve_columns = ["x", "generating_signal"] + [f"d{d}_cv_selected" for d in ORDERS]
curve_rows = []
for x_value in true_grid_x:
    if x_value <= X0:
        fitted_values = [
            np.interp(x_value, X[:N], predictions[(d, "CV")].fit.trend) for d in ORDERS
        ]
    else:
        step = (x_value - X0) / DX
        fitted_values = [
            predictions[(d, "CV")].fit.trend[-1] + predictions[(d, "CV")].slope * step
            for d in ORDERS
        ]
    curve_rows.append([x_value, np.sin(x_value), *fitted_values])
write_csv("forecast_curve.csv", curve_columns, curve_rows)

a.set(title="(a) CV-selected trends and extrapolation", xlabel="$x$", ylabel="Value", xlim=(0, X_MAX))
b.set(title="(b) Extrapolation (zoom)", xlabel="$x$", ylabel="Value", xlim=(X0 - 0.12, X_MAX))
c.set(title="(c) CV profiles by order", xlabel="Normalized smoothness $S$", ylabel="CV RMSE", xlim=(0, 1))
e.set(title="(d) Recovery and extrapolation error", xlabel="Difference order $d$", ylabel="RMSE")
all_a, all_b = [true_grid_y, YH, Y[N:]], [np.sin(forecast_x), Y[N:]]
for d in ORDERS:
    pred = predictions[(d, "CV")]
    all_a.extend([pred.fit.trend, pred.forecast])
    all_b.append(pred.forecast)
low_a, high_a = min(float(np.min(v)) for v in all_a), max(float(np.max(v)) for v in all_a)
pad_a = max(0.08 * (high_a - low_a), 0.12)
a.set_ylim(low_a - pad_a, high_a + pad_a)
low_b, high_b = min(float(np.min(v)) for v in all_b), max(float(np.max(v)) for v in all_b)
pad_b = max(0.10 * (high_b - low_b), 0.08)
b.set_ylim(low_b - pad_b, high_b + pad_b)
legend_handles = [
    Line2D([0], [0], color="#202020", lw=1.55, linestyle="-", label="Generating signal"),
    Line2D([0], [0], color="#8b929a", marker="o", linestyle="None", markersize=4,
           alpha=0.58, label="Training observations"),
    Line2D([0], [0], color="#555f6b", marker="o", linestyle="None", markersize=4,
           alpha=0.48, label="Held-out observations"),
]
legend_handles.extend(
    Line2D([0], [0], color=color, lw=1.55, linestyle="-", label=f"$d={d}$")
    for d, color in zip(ORDERS, colors)
)
fig.legend(handles=legend_handles, ncol=5, frameon=False,
           loc="outside upper center", fontsize=6.7,
           columnspacing=1.0, handlelength=1.6, labelspacing=0.3)
offset = 0.19
e.bar(np.asarray(ORDERS) - offset, [row["trend_rmse"] for row in per_order_cv],
      width=0.36, color=palette[4], alpha=0.82, label="Trend")
e.bar(np.asarray(ORDERS) + offset, [row["forecast_signal_rmse_17"] for row in per_order_cv],
      width=0.36, color=palette[5], alpha=0.78, label="Forecast (17-step)")
e.set_xticks(ORDERS)
e.legend(frameon=False, loc="upper right")
for ax in axes.flat:
    ax.grid(alpha=0.14, linewidth=0.5)
    ax.set_axisbelow(True)
for ext in ("pdf", "svg", "png"):
    af.save_figure(fig, OUT / f"order_forecast.{ext}", dpi=260 if ext == "png" else 160)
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

def texrow(label, row):
    values = [
        label, str(row["order"]), f'{row["smoothness"]:.4f}',
        texnum(row["penalty"]), f'{row["cv_rmse"]:.4f}',
        f'{row["trend_rmse"]:.4f}', f'{row["forecast_signal_rmse_8"]:.4f}',
        f'{row["forecast_signal_rmse_17"]:.4f}', texnum(row["forecast_slope"]),
    ]
    return " & ".join(values) + r"\\"

selector_labels = {
    "CV": "CV (joint)", "GCV": "GCV",
    "AICc": r"$\mathrm{AICc}_{\RSS}$",
    "BIC_local": r"$\mathrm{BIC}_{\RSS}$ (local)",
    "SURE": "SURE", "Oracle": "Training oracle",
}
table = [
    r"\begin{table*}[t]", r"\centering\scriptsize", r"\setlength{\tabcolsep}{3.2pt}",
    r"\caption{Difference-order and smoothness selection on the original seed-32 noisy-sine realization. The 64 training observations are unchanged from Experiment001. The first eight held-out observations are also unchanged; nine additional future observations extend the evaluation horizon to 17 steps (approximately $x=8$). Forecast RMSE is evaluated against the latent generating signal and is never used for selection. The continuation slope is the ordinary least-squares slope over the final eight fitted trend values. The order-zero CV/GCV profile is flat and uses the interpolation right-limit tie convention. Residual BIC has an unattained interpolation infimum; its interior row is local only. SURE uses known noise variance, and the oracle uses the known training signal.}",
    r"\label{tab:selector-comparison}", r"\begin{tabular}{@{}lrrrrrrrr@{}}", r"\toprule",
    r"Selector & $d$ & $S$ & $\lambda$ & CV RMSE & Trend RMSE & Forecast RMSE (8) & Forecast RMSE (17) & $\widehat b_d$\\",
    r"\midrule", r"\multicolumn{9}{l}{\emph{Conditional CV selection by difference order}}\\",
    *[texrow("CV", row) for row in per_order_cv],
    r"\midrule", r"\multicolumn{9}{l}{\emph{Joint selection across order and smoothness}}\\",
    *[texrow(selector_labels[name], row) for name, row in joint.items()],
    r"\bottomrule", r"\end{tabular}", r"\end{table*}",
]
(OUT / "selection_table.tex").write_text("\n".join(table) + "\n", encoding="utf-8")

cv_winner = joint["CV"]
best_8 = min(per_order_cv, key=lambda row: row["forecast_signal_rmse_8"])
best_17 = min(per_order_cv, key=lambda row: row["forecast_signal_rmse_17"])
largest_slope = max(per_order_cv, key=lambda row: abs(row["forecast_slope"]))
findings_text = (
    f"Joint CV selects $d={cv_winner['order']}$ and $S={cv_winner['smoothness']:.5f}$ "
    f"(CV RMSE {cv_winner['cv_rmse']:.4f}). "
    f"Among the six CV-selected fits, the smallest held-out signal RMSE is "
    f"{best_8['forecast_signal_rmse_8']:.4f} over eight steps for $d={best_8['order']}$, "
    f"and {best_17['forecast_signal_rmse_17']:.4f} over 17 steps for $d={best_17['order']}$ "
    f"These forecast comparisons are evaluation-only, not selection rules. "
    f"The largest absolute continuation slope is "
    f"$|\\widehat b_d|={abs(largest_slope['forecast_slope']):.4g}$ "
    f"at $d={largest_slope['order']}$; the forecast endpoint at "
    f"$x=8$ is {largest_slope['forecast_endpoint_x8']:.4g}. "
    "This single synthetic realization does not establish a general order or forecast-risk ranking.\n"
)
(OUT / "findings.tex").write_text(findings_text, encoding="utf-8")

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

files = sorted(path for path in OUT.iterdir() if path.is_file() and path.name != "manifest.json")
manifest = {
    "experiment": "experiment002",
    "purpose": "extend Experiment001 to difference order five and 17-step holdout ending at x approximately 8",
    "source_sha": os.getenv("GITHUB_SHA", "local"),
    "runner": os.getenv("RUNNER_NAME", "local"),
    "python": platform.python_version(), "numpy": np.__version__,
    "scipy": scipy.__version__, "matplotlib": matplotlib.__version__,
    "awesomefigures": getattr(af, "__version__", "unknown"),
    "font": Path(font).name, "seed": SEED, "n_train": N,
    "horizon_original": H_BASE, "horizon_extended": H_LONG,
    "x_origin": X0, "x_axis_max": X_MAX, "window": WINDOW,
    "orders": list(ORDERS), "grid": [-25.0, 35.0, 6001],
    "mu": MU, "noise_sd": SIGMA, "forecast_method": "local_linear",
    "forecast_slope_definition": "OLS slope on final eight fitted trend values",
    "holdout_policy": "first eight held-out observations preserved exactly; nine additional held-out observations added",
    "experiment001_parity": spectral_checks,
    "conditional_cv": per_order_cv, "joint": joint,
    "max_abs_slope_order": largest_slope["order"],
    "files_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in files},
}
(OUT / "manifest.json").write_text(
    json.dumps(json_clean(manifest), indent=2, allow_nan=False) + "\n", encoding="utf-8"
)
print(json.dumps(json_clean({
    "conditional_cv": per_order_cv, "joint": joint,
    "max_abs_slope_order": largest_slope["order"],
}), indent=2, allow_nan=False))
