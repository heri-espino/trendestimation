"""Render the publication figure from frozen numeric outputs; no fitting or RNG."""
from pathlib import Path
import csv
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, FixedFormatter
from matplotlib import font_manager
from cycler import cycler
import awesomefigures as af

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "experiments" / "experiment003" / "outputs"
INPUTS = ("series.csv", "fits_forecasts.csv", "forecast_curve.csv",
          "profiles.csv", "all_order_selections.csv", "forecast_coefficients.csv",
          "selection_table.tex")
manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
assert manifest["n_train"] == 64 and manifest["forecast_horizon"] == 7
assert manifest["polynomial_degrees"] == list(range(6))
assert manifest["pls_difference_orders"] == list(range(1, 7))
def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify(name):
    raw = (DATA / name).read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    expected = manifest["files_sha256"][name]
    # Git may normalize newline bytes on checkout; no numeric content changes.
    assert expected in {sha(raw), sha(lf), sha(lf.replace(b"\n", b"\r\n"))}, name

for name in INPUTS:
    verify(name)

def rows(name):
    with (DATA / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def col(data, name):
    return np.array([float(r[name]) for r in data])

series = rows("series.csv")
fits = rows("fits_forecasts.csv")
curve = rows("forecast_curve.csv")
profiles = rows("profiles.csv")
selected = sorted((r for r in rows("all_order_selections.csv") if r["criterion"] == "CV"),
                  key=lambda r: int(r["degree"]))
coeffs = sorted(rows("forecast_coefficients.csv"), key=lambda r: int(r["polynomial_degree"]))
n = manifest["n_train"]
degrees = np.arange(6)
assert len(series) == len(fits) == 71
assert [r["partition"] for r in series] == ["train"] * n + ["held_out"] * 7
for key in ("x", "signal", "observation"):
    np.testing.assert_array_equal(col(series, key), col(fits, key))
assert [int(r["degree"]) for r in selected] == list(degrees)
assert [int(r["polynomial_degree"]) for r in coeffs] == list(degrees)
x, y, truth = (col(series, key) for key in ("x", "observation", "signal"))
x0, xmax = x[n - 1], manifest["x_axis_max"]
cx = col(curve, "x")
assert np.isclose(cx[-1], xmax)
dx = x[1] - x[0]
window = manifest["window"]

af.set_style("elegante", palette="okabe-ito", font="STIXGeneral",
             use_tex=False, rasterize=False)
font = font_manager.findfont("STIXGeneral", fallback_to_default=False)
plt.rcParams.update({
    "font.family": "STIXGeneral", "mathtext.fontset": "stix",
    "font.size": 8.5, "axes.titlesize": 9.0, "axes.labelsize": 9,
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
alpha = 0.60
fig, (a, b, c) = plt.subplots(1, 3, figsize=(7.15, 2.95),
                              gridspec_kw={"width_ratios": [1.12, 1, 1]})
fig.subplots_adjust(left=.07, right=.988, bottom=.19, top=.70, wspace=.40)
a.axvspan(x0, xmax, color="#8a8a8a", alpha=.065, zorder=0)
a.axvline(x0, color="#555555", ls=":", lw=.8, alpha=.8)
a.plot(cx, col(curve, "generating_signal"), color="#202020", lw=1.35,
       linestyle="-", marker="", zorder=2)
a.scatter(x[:n], y[:n], s=10, color="#8b929a", alpha=.55,
          edgecolors="none", marker="o", zorder=3)
a.scatter(x[n:], y[n:], s=12, color="#555f6b", alpha=.48,
          edgecolors="none", marker="o", zorder=3)
trend_errors, forecast_errors = [], []
for p, row, coef, color in zip(degrees, selected, coeffs, colors):
    values = col(fits, f"p{p}_CV")
    # Historical values are exactly the saved fit, with straight segments.
    # The continuation is the saved dense polynomial curve, joined at its anchor.
    continuation = cx > x0
    fx = np.r_[x0, cx[continuation]]
    fy = np.r_[values[n - 1], col(curve, f"p{p}_cv_selected")[continuation]]
    u = (fx - x0) / (dx * (window - 1))
    polynomial = float(coef["forecast_anchor"]) + sum(
        float(coef[f"c{j}"]) * u**j for j in range(1, 6))
    np.testing.assert_allclose(fy, polynomial, rtol=1e-10, atol=1e-10)
    future_u = (x[n:] - x0) / (dx * (window - 1))
    future = float(coef["forecast_anchor"]) + sum(
        float(coef[f"c{j}"]) * future_u**j for j in range(1, 6))
    np.testing.assert_allclose(values[n:], future, rtol=1e-10, atol=1e-10)
    a.plot(x[:n], values[:n], color=color, lw=1.35, alpha=alpha,
           linestyle="-", marker="", zorder=4)
    a.plot(fx, fy, color=color, lw=1.35, alpha=alpha,
           linestyle="-", marker="", zorder=4)
    pr = [r for r in profiles if int(r["polynomial_degree"]) == p]
    assert len(pr) == 6001
    s, cv = col(pr, "smoothness"), np.sqrt(col(pr, "CV"))
    assert np.all(np.diff(s) >= 0) and np.all(np.isfinite(cv))
    b.plot(s, cv, color=color, lw=1.35, alpha=alpha,
           linestyle="-", marker="")
    tr, fr = float(row["trend_rmse"]), float(row["forecast_signal_rmse"])
    np.testing.assert_allclose([tr, fr],
        [np.sqrt(np.mean((values[:n]-truth[:n])**2)),
         np.sqrt(np.mean((values[n:]-truth[n:])**2))], rtol=1e-10, atol=1e-10)
    trend_errors.append(tr)
    forecast_errors.append(fr)

a.set(title="(a) CV-selected trends and\npolynomial extrapolation",
      xlabel="$x$", ylabel="Value", xlim=(0, xmax), ylim=(-1.65, 1.7))
a.set_xticks([0, 2, 4, 6, 7])
a.set_yticks([-1.5, -1, -.5, 0, .5, 1, 1.5])
b.set(title="(b) CV profiles by\npolynomial degree",
      xlabel="Normalized smoothness $S_q$", ylabel="CV RMSE", xlim=(0, 1))
b.set_xticks([0, .25, .5, .75, 1], labels=["0", "0.25", "0.5", "0.75", "1"])
c.set(title="(c) Trend recovery and\n7-step forecast error",
      xlabel="Polynomial degree $p$", ylabel="RMSE", xlim=(-.55, 5.55))
c.bar(degrees-.19, trend_errors, width=.36, color=palette[4], alpha=.82, label="Trend")
c.bar(degrees+.19, forecast_errors, width=.36, color=palette[5], alpha=.78,
      label="Forecast (7-step)")
c.xaxis.set_major_locator(FixedLocator(degrees))
c.xaxis.set_major_formatter(FixedFormatter([str(p) for p in degrees]))
c.minorticks_off()
c.set_yticks([0, .25, .50, .75])
c.set_ylim(0, .79)
c.legend(frameon=False, loc="upper center", fontsize=6.7, handlelength=1.0,
         bbox_to_anchor=(.50, 1.0))
handles = [
    Line2D([0], [0], color="#202020", lw=1.35, label="Generating signal"),
    Line2D([0], [0], color="#8b929a", marker="o", linestyle="None",
           markersize=3.5, alpha=.55, label="Training observations"),
    Line2D([0], [0], color="#555f6b", marker="o", linestyle="None",
           markersize=3.5, alpha=.48, label="Held-out observations"),
]
names = ("constant", "linear", "quadratic", "cubic", "quartic", "quintic")
handles.extend(Line2D([0], [0], color=color, lw=1.5, alpha=alpha,
                      label=f"$p={p}$ ({names[p]})") for p, color in zip(degrees, colors))
fig.legend(handles=handles, ncol=4, loc="upper center", bbox_to_anchor=(.5, .99),
           frameon=False, fontsize=7, columnspacing=1.0, handlelength=1.5,
           labelspacing=.35)
for ax in (a, b, c):
    ax.grid(alpha=.13, linewidth=.5)
    ax.set_axisbelow(True)
fig.canvas.draw()
assert len(fig.axes) == 3
assert [t.get_text() for t in c.get_xticklabels()] == ["0", "1", "2", "3", "4", "5"]
assert all(line.get_alpha() == alpha for line in b.lines)
assert all(line.get_marker() in ("", "None", None, " ") for line in [*a.lines, *b.lines])
# Direct save avoids helper-side automatic tick recalculation.
for ext in ("pdf", "svg", "png"):
    fig.savefig(HERE / f"order_forecast.{ext}", dpi=300, facecolor="white")
plt.close(fig)
report = {"source_manifest": manifest["source_sha"], "inputs_sha256":
          {name: manifest["files_sha256"][name] for name in INPUTS},
          "layout": [1, 3], "line_alpha": alpha, "degree_ticks": list(range(6)),
          "font": Path(font).name, "trend_rmse": trend_errors,
          "forecast_signal_rmse": forecast_errors,
          "outputs_sha256": {f"order_forecast.{ext}": sha((HERE/f"order_forecast.{ext}").read_bytes())
                             for ext in ("pdf", "svg", "png")}}
(HERE / "render_manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
