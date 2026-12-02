"""Controlled PLS forecast sensitivity: d, mu and diagonal W."""
from pathlib import Path
from math import comb
import csv
import json
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
N, PERIOD, SEED, HORIZON, GRID_SIZE = 288, 48, 32, 8, 2001
DELTA = 0.15

def build_data():
    t = np.arange(1, N + 1)
    omega = np.select([t <= 96, t <= 192], [1.5, 1.0], default=0.5)
    signal = np.sin(2 * np.pi * t / PERIOD)
    y = signal + 0.4 * np.random.default_rng(SEED).normal(size=N) / np.sqrt(omega)
    return t, y, signal, omega

def prepare_spectral(y, d, omega, mu):
    n = len(y)
    D = np.diff(np.eye(n), n=d, axis=0)
    p = np.sqrt(np.asarray(omega, dtype=float))
    L = D / p[None, :]
    _, sigma, Vt = np.linalg.svd(L, full_matrices=False)
    V = Vt.T
    rho = sigma**2
    b = (Vt @ (L.T @ np.ones(n-d))) / rho
    z = Vt @ (p * y) - mu * b
    return dict(y=np.asarray(y), d=d, mu=mu, omega=np.asarray(omega),
                D=D, p=p, L=L, V=V, Vt=Vt, rho=rho, b=b, z=z, B=V**2)

def lambda_from_s(rho, s):
    if s <= 0:
        return 0.0
    if s >= 1:
        return float("inf")
    odds = s / (1.0 - s)
    return brentq(lambda lam: np.mean(lam*rho/(1.0+lam*rho))-s,
                  odds/np.max(rho), odds/np.min(rho), xtol=1e-12)

def criterion_weights(rho, s):
    if s <= 0:
        return rho.copy()  # right-limit direction; CV is scale invariant
    if s >= 1:
        return np.ones_like(rho)
    lam = lambda_from_s(rho, s)
    return lam*rho/(1.0+lam*rho)

def evaluate_cv(model, s):
    w = criterion_weights(model["rho"], s)
    e = model["V"] @ (w * model["z"])
    complement = model["B"] @ w
    weighted = e / complement
    raw = weighted / model["p"]
    return float(np.mean(weighted**2)), float(np.mean(raw**2))

def fit_at_s(model, s):
    if s <= 0:
        w = np.zeros_like(model["rho"])
        lam = 0.0
    elif s >= 1:
        w = np.ones_like(model["rho"])
        lam = float("inf")
    else:
        lam = lambda_from_s(model["rho"], s)
        w = lam*model["rho"]/(1.0+lam*model["rho"])
    tau = model["y"] - (model["V"] @ (w*model["z"])) / model["p"]
    return lam, w, tau

def select_model(y, d, omega, mu, s_grid):
    model = prepare_spectral(y, d, omega, mu)
    profile = []
    for s in s_grid:
        weighted, raw = evaluate_cv(model, float(s))
        lam = lambda_from_s(model["rho"], float(s))
        profile.append((float(s), lam, weighted, raw))
    profile = np.asarray(profile, dtype=float)
    idx = int(np.argmin(profile[:, 2]))
    s_star, lam_star = float(profile[idx, 0]), float(profile[idx, 1])
    lam_fit, w_fit, tau = fit_at_s(model, s_star)
    model.update(s_grid=s_grid, profile=profile, selected_index=idx,
                 s_star=s_star, lambda_star=lam_star, lambda_fit=lam_fit,
                 w_fit=w_fit, tau=tau,
                 weighted_cv_rmse=float(np.sqrt(profile[idx, 2])),
                 raw_cv_rmse=float(np.sqrt(profile[idx, 3])))
    return model

def forecast_continuation(tau, d, mu, horizon):
    forecasts = []
    for h in range(1, horizon + 1):
        value = sum(comb(h+k-1, k) * np.diff(tau, n=k)[-1]
                    for k in range(d))
        value += mu * comb(h+d-1, d)
        forecasts.append(value)
    return np.asarray(forecasts)

def candidate_configurations(omega):
    identity = np.ones_like(omega)
    mu = {d: DELTA / comb(HORIZON+d-1, d) for d in (1, 2, 3)}
    return [
        dict(key="d1_mu_nonzero_WI", label=r"$d=1,\ \mu=0.01875,\ W=I$",
             panel_label=r"$d=1$", d=1, mu=mu[1], omega=identity, weight_label="I"),
        dict(key="d2_mu_nonzero_WI", label=r"$d=2,\ \mu=0.004167,\ W=I$",
             panel_label=r"$d=2$", d=2, mu=mu[2], omega=identity, weight_label="I"),
        dict(key="d3_mu_nonzero_WI", label=r"$d=3,\ \mu=0.00125,\ W=I$",
             panel_label=r"$d=3$", d=3, mu=mu[3], omega=identity, weight_label="I"),
        dict(key="d3_mu_zero_WI", label=r"$d=3,\ \mu=0,\ W=I$",
             panel_label=r"$\mu=0$", d=3, mu=0.0, omega=identity, weight_label="I"),
        dict(key="d3_mu_nonzero_Wdiag", label=r"$d=3,\ \mu=0.00125,\ W=\diag(\omega)$",
             panel_label=r"$W=\mathrm{diag}(\omega)$", d=3, mu=mu[3], omega=omega, weight_label="diag(omega)"),
    ]

def validate_model(model, forecast, horizon):
    y, omega, d, mu = model["y"], model["omega"], model["d"], model["mu"]
    n = len(y)
    lam = model["lambda_star"]
    assert np.isfinite(lam) and lam > 0
    Q = model["D"].T @ model["D"]
    rhs = omega*y + lam*mu*model["D"].T@np.ones(n-d)
    direct = np.linalg.solve(np.diag(omega)+lam*Q, rhs)
    fit_error = float(np.max(np.abs(direct-model["tau"])))
    np.testing.assert_allclose(direct, model["tau"], rtol=2e-8, atol=2e-8)

    e = model["V"] @ (model["w_fit"]*model["z"])
    complement = model["B"] @ model["w_fit"]
    deletion_error = 0.0
    for i in (0, 95, 96, 191, 192, 287):
        omega_del = omega.copy()
        omega_del[i] = 0.0
        rhs_del = omega_del*y + lam*mu*model["D"].T@np.ones(n-d)
        deleted = np.linalg.solve(np.diag(omega_del)+lam*Q, rhs_del)
        direct_resid = model["p"][i]*(y[i]-deleted[i])
        spectral_resid = e[i]/complement[i]
        deletion_error = max(deletion_error, abs(direct_resid-spectral_resid))
    assert deletion_error < 2e-7

    Dext = np.diff(np.eye(n+horizon), n=d, axis=0)
    omega_ext = np.r_[omega, np.zeros(horizon)]
    rhs_ext = np.r_[omega*y, np.zeros(horizon)] + lam*mu*Dext.T@np.ones(n+horizon-d)
    extended = np.linalg.solve(np.diag(omega_ext)+lam*(Dext.T@Dext), rhs_ext)
    combined = np.r_[model["tau"], forecast]
    continuation_error = float(np.max(np.abs(extended-combined)))
    np.testing.assert_allclose(extended, combined, rtol=2e-7, atol=2e-7)
    np.testing.assert_allclose((Dext@combined)[-horizon:], mu, atol=2e-10)
    return dict(fit_max_abs_error=fit_error,
                sampled_deletion_max_abs_error=float(deletion_error),
                extended_system_max_abs_error=continuation_error)

def main():
    HERE.mkdir(parents=True, exist_ok=True)
    t, y, signal, omega_true = build_data()
    s_grid = np.linspace(0.0, 1.0, GRID_SIZE)
    configs = candidate_configurations(omega_true)
    palette = {
        "d1_mu_nonzero_WI": "#0072B2",
        "d2_mu_nonzero_WI": "#D55E00",
        "d3_mu_nonzero_WI": "#009E73",
        "d3_mu_zero_WI": "#6B7280",
        "d3_mu_nonzero_Wdiag": "#CC79A7",
    }
    models, forecasts, results, checks = {}, {}, [], {}
    for cfg in configs:
        model = select_model(y, cfg["d"], cfg["omega"], cfg["mu"], s_grid)
        forecast = forecast_continuation(model["tau"], cfg["d"], cfg["mu"], HORIZON)
        checks[cfg["key"]] = validate_model(model, forecast, HORIZON)
        models[cfg["key"]] = model
        forecasts[cfg["key"]] = forecast
        results.append(dict(
            key=cfg["key"], configuration=cfg["label"], d=cfg["d"], mu=cfg["mu"],
            W=cfg["weight_label"], selected_s=model["s_star"],
            lambda_star=model["lambda_star"],
            weighted_cv_rmse=model["weighted_cv_rmse"],
            raw_cv_rmse=model["raw_cv_rmse"], forecast_h8=float(forecast[-1]),
        ))

    # Check the predeclared common direct reference contribution at H=8.
    for d in (1, 2, 3):
        mu_d = DELTA/comb(HORIZON+d-1, d)
        assert abs(mu_d*comb(HORIZON+d-1, d)-DELTA) < 1e-14

    with (HERE/"results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    with (HERE/"profiles.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["key","smoothness","lambda","weighted_cv_mse","raw_cv_mse"])
        for cfg in configs:
            for row in models[cfg["key"]]["profile"]:
                writer.writerow([cfg["key"], *row])
    with (HERE/"fits.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time","observation","signal","true_weight"]+[c["key"] for c in configs])
        for i in range(N):
            writer.writerow([int(t[i]), y[i], signal[i], omega_true[i]]+
                            [models[c["key"]]["tau"][i] for c in configs])
    with (HERE/"forecasts.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["time","key","forecast"])
        for cfg in configs:
            for h, value in enumerate(forecasts[cfg["key"]], start=1):
                writer.writerow([N+h, cfg["key"], value])

    table = [
        r"\begin{tabular}{@{}lrrrrr@{}}",
        r"\toprule",
        r"Configuration & $s^\star$ & $\lambda(s^\star)$ & Weighted CV & Raw CV & Forecast ($h=8$)\\",
        r"\midrule",
    ]
    for row in results:
        table.append(
            f'{row["configuration"]} & {row["selected_s"]:.4f} & '
            f'{row["lambda_star"]:.2f} & {row["weighted_cv_rmse"]:.4f} & '
            f'{row["raw_cv_rmse"]:.4f} & {row["forecast_h8"]:.4f}' + r"\\"
        )
    table += [r"\bottomrule", r"\end{tabular}"]
    (HERE/"table.tex").write_text("\n".join(table)+"\n", encoding="utf-8")

    plt.rcParams.update({
        "font.family":"DejaVu Sans", "font.size":7.2, "axes.labelsize":7.2,
        "axes.titlesize":8.0, "xtick.labelsize":6.5, "ytick.labelsize":6.5,
        "legend.fontsize":6.2, "axes.spines.top":False,
        "axes.spines.right":False, "pdf.fonttype":42, "ps.fonttype":42,
    })
    fig, axes = plt.subplots(1, 3, figsize=(7.15, 3.65), layout="constrained")
    horizon_times = np.arange(N, N+HORIZON+1)
    def panel(ax, keys, labels, start, title, ylim=None):
        mask = t >= start
        ax.axvspan(N, N+HORIZON+0.5, color="#D55E00", alpha=0.07, zorder=0)
        ax.scatter(t[mask], y[mask], s=5, color="#A3A9B3", alpha=0.65,
                   label="Observed data", zorder=2)
        ax.plot(t[mask], signal[mask], color="#202B38", ls=":", lw=1.0,
                label="Generating sine component")
        for key in keys:
            model = models[key]
            color = palette[key]
            ax.plot(t[mask], model["tau"][mask], color=color, lw=1.35,
                    label=labels[key])
            ax.plot(horizon_times, np.r_[model["tau"][-1], forecasts[key]],
                    color=color, lw=1.45, ls="--")
        ax.axvline(N, color="#64748b", lw=0.75, ls=":")
        ax.set(xlim=(start, N+HORIZON+1), xlabel="Time", ylabel="Value", title=title)
        if ylim is not None:
            ax.set_ylim(*ylim)
        ax.grid(alpha=0.14, lw=0.45)
        ax.legend(frameon=False, loc="best", handlelength=1.7, borderpad=0.2,
                  labelspacing=0.25)
    panel(axes[0], ["d1_mu_nonzero_WI","d2_mu_nonzero_WI","d3_mu_nonzero_WI"],
          {"d1_mu_nonzero_WI":r"$d=1$", "d2_mu_nonzero_WI":r"$d=2$", "d3_mu_nonzero_WI":r"$d=3$"},
          1, "(a) Difference order", (-1.8, 1.9))
    panel(axes[1], ["d3_mu_zero_WI","d3_mu_nonzero_WI"],
          {"d3_mu_zero_WI":r"$\mu=0$", "d3_mu_nonzero_WI":r"$\mu=\mu_3$"},
          241, "(b) Reference mean", (-1.8, 1.9))
    panel(axes[2], ["d3_mu_nonzero_WI","d3_mu_nonzero_Wdiag"],
          {"d3_mu_nonzero_WI":r"$W=I$", "d3_mu_nonzero_Wdiag":r"$W=\mathrm{diag}(\omega)$"},
          241, "(c) Fidelity weights", (-1.8, 2.8))
    fig.suptitle("Historical LOOCV selection; forecast continuation uses the same selected fit",
                 fontsize=8.2)
    for ext in ("pdf","png","svg"):
        fig.savefig(HERE/f"model_sensitivity.{ext}", dpi=240)
    plt.close(fig)

    meta = dict(
        n=N, period=PERIOD, seed=SEED, noise_sd=0.4, heteroskedastic=True,
        weight_pattern={"first_96":1.5,"second_96":1.0,"last_96":0.5},
        variance="0.16 / omega_t", smoothness_grid_size=GRID_SIZE,
        reference_displacement=DELTA, reference_values={str(d):DELTA/comb(HORIZON+d-1,d) for d in (1,2,3)},
        forecast_horizon=HORIZON, configurations=results, verification=checks,
        no_future_observations=True, no_forecast_error_or_test_score=True,
        interpretation="s is selected by historical weighted LOOCV within each fixed (d,mu,W) configuration; d, mu and W are compared as pre-specified model specifications, not jointly optimized."
    )
    (HERE/"verification.json").write_text(json.dumps(meta, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))

if __name__ == "__main__":
    main()
