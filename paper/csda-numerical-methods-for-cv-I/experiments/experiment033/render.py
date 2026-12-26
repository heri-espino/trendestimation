"""Render only (no new searches): validated three-order results, Experiment031 style."""
import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
PREVIOUS = HERE.parent / "experiment031"
SOURCE_BLOB = "a0f94c5e4fedaa9b47edbe36f8d5ba49eeec87b0"
spec = importlib.util.spec_from_file_location("previous_style", PREVIOUS / "render.py")
prev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)

def read(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))

def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def verify(source):
    results = source / "results/published"
    if not results.is_dir():
        results = source / "results/full"  # Earlier archive layout
    raw = results / "matched_timing_benchmark/new_timings.csv"
    data = raw.read_bytes()
    lf = data.replace(b"\r\n", b"\n")
    assert SOURCE_BLOB in {blob(data), blob(lf), blob(lf.replace(b"\n", b"\r\n"))}, "Unexpected source timing blob"
    rows = read(raw)
    expected = set(itertools.product((1,2,3), prev.NS, prev.MS, prev.CS, range(31), prev.METHODS))
    seen = set()
    groups = {}
    for row in rows:
        key = (int(row["d"]), int(row["n"]), int(row["M"]), row["criterion"], int(row["seed"]), row["method"])
        assert key in expected and key not in seen
        seen.add(key)
        assert row["status"] == "complete" and int(row["completed"]) == int(row["planned"]) == key[2]
        assert row["same_minimum"] == "1" and float(row["regret"]) == 0
        groups.setdefault(key[:4] + key[5:], []).append(row)
    assert seen == expected
    summary = read(OUT / "cell_summary.csv")
    index = {}
    for row in summary:
        key = (int(row["d"]), int(row["n"]), int(row["M"]), row["criterion"], row["method"])
        assert key not in index and len(groups[key]) == int(row["count"]) == 31
        for metric in ("first_ms", "total_ms"):
            vals = [float(x[metric]) for x in groups[key]]
            assert all(np.isfinite(v) and v > 0 for v in vals)
            np.testing.assert_allclose(float(row[metric+"_median"]), np.median(vals), rtol=1e-12, atol=0)
        index[key] = row
    assert set(index) == set(groups)
    # Verify the archived forecast series and the corresponding version of Figure 1.
    new = results / "reference_and_forecasting"
    old = HERE.parent / "experiment021/outputs"
    new_series = read(new / "forecast_series.csv")
    old_series = read(old / "linear_forecast_series.csv")
    assert len(new_series) == len(old_series) == 128
    fields = ("x", "signal", "observation") + tuple(f"d{d}_{c}" for d in (1,2,3) for c in prev.CS)
    for k in fields:
        np.testing.assert_allclose([float(r[k]) for r in new_series], [float(r[k]) for r in old_series], rtol=2e-5, atol=2e-7, err_msg=k)
    assert [r["region"] for r in new_series] == [r["region"] for r in old_series]
    roots = read(results / "cv_nonconvexity/stationary_points.csv")
    assert len(roots) == 3
    if "mu" in roots[0]:
        # Figure 1 with complete-stencil deletion and the observed mean third difference.
        assert [row["type"] for row in roots] == ["minimum", "maximum", "minimum"]
        expected = {
            "mu": [0.0005865443814] * 3,
            "log_lambda": [-3.1472419841, -0.0128951240, 4.1871396981],
            "smoothness": [0.3178338356, 0.6490184740, 0.8483171840],
            "cv_rmse": [0.5667053105, 0.5970305101, 0.5686051251],
            "reconstruction_rmse": [0.3851836986, 0.2352511006, 0.1670363072],
        }
    else:
        # The original Zenodo v1.0.0 deposit used a fixed zero reference.
        archived = read(HERE.parent / "experiment005/outputs/stationary.csv")
        expected = {k: [float(r[k]) for r in archived]
                    for k in ("log_lambda", "smoothness", "cv_rmse")}
    for key, values in expected.items():
        np.testing.assert_allclose([float(r[key]) for r in roots], values,
                                   rtol=2e-5, atol=2e-7, err_msg=key)
    return index

TOTAL_LOG_LIMITS = (1e-2, 1e6)
TIMING_MARKERS = {"SVD": "s", "Right": "o", "Gram": "^", "Banded": "X", "Naive": "*"}
TIMING_ALPHA = 0.8


def render(index, *, log_only=False):
    # Preserve the archived colors by method, independently of legend order.
    palette = prev.configure_palette()
    old = json.loads((PREVIOUS / "outputs/manifest.json").read_text(encoding="utf-8"))
    assert palette["styles"] == old["palette"]["styles"], "Original palette did not reproduce"
    assert set(TIMING_MARKERS) == set(prev.METHODS)
    original = {style["method"]: style for style in palette["styles"]}
    palette["styles"] = [dict(original[m], marker=mk, alpha=TIMING_ALPHA)
                         for m, mk in TIMING_MARKERS.items()]
    styles = {}
    for method, marker in TIMING_MARKERS.items():
        k = prev.METHODS.index(method)
        styles[method] = dict(color=matplotlib.colors.to_rgb(prev.COLORS[k]), alpha=TIMING_ALPHA,
                              marker=marker, ms=3.2, label=prev.LABELS[k])
    prev.OUT = OUT
    for metric, name in (("first_ms", "first_score"), ("total_ms", "total_elapsed")):
        values = [float(r[metric+"_median"]) for r in index.values()]
        for log in ((True,) if log_only else (True, False)):
            name2 = name + ("_log" if log else "")
            sc = old["scales"][name2]
            total_log = log and metric == "total_ms"
            low, high = TOTAL_LOG_LIMITS if total_log else sc["limits"]
            assert max(values) <= high and (not log or min(values) >= low), "Scale would clip data"
            if total_log:
                ylim = TOTAL_LOG_LIMITS
            elif log:
                ylim = (low / 1.18, high * 1.04)
            else:
                ylim = (low - .055 * (high - low), high + .015 * (high - low))
            for d in (1, 2, 3):
                fig, axes = plt.subplots(2, 3, figsize=(7.15, 3.85), sharex=True, sharey=True)
                fig.subplots_adjust(left=.16, right=.98, bottom=.17, top=.83, hspace=.35, wspace=.30)
                for i, M in enumerate(prev.MS):
                    for j, c in enumerate(prev.CS):
                        ax = axes[i,j]
                        for m, style in styles.items():
                            rr = [index[d,n,M,c,m] for n in prev.NS]
                            v = [float(r[metric+"_median"]) for r in rr]
                            ax.plot(range(len(prev.NS)), v, color=style["color"], lw=1.2,
                                    alpha=style["alpha"], marker="None", linestyle="-")
                            ax.plot(range(len(prev.NS)), v, **style, ls="none",
                                    markeredgewidth=.65, zorder=5, clip_on=False)
                        if log:
                            ax.set_yscale("log")
                        else:
                            ax.set_yticks(sc["ticks"])
                            ax.ticklabel_format(axis="y", style="sci", scilimits=(-2,4))
                        ax.set_xticks(range(len(prev.NS)), labels=[str(x) for x in prev.NS])
                        ax.set_xlim(-.35, len(prev.NS)-1+.35)
                        ax.set_ylim(*ylim)
                        prev.style_axes(ax, xbounds=(0,len(prev.NS)-1), ybounds=(low,high))
                        ax.tick_params(axis="x", bottom=True, labelbottom=i==1, labelsize=7, rotation=0)
                        ax.tick_params(axis="y", left=True, labelleft=j==0, labelsize=8)
                        if i==0: ax.set_title(c.upper(), fontsize=10, pad=6)
                        if j==0: ax.set_ylabel(f"$M={M}$\nTime (ms)", labelpad=6)
                        if i==1: ax.set_xlabel("$n$", labelpad=2)
                if total_log:
                    axes[0, 0].set_yticks([1e-2, 1, 1e2, 1e4, 1e6])
                    assert all(ax.get_ylim() == ylim for ax in axes.flat)
                handles = [Line2D([0], [0], **style, lw=1.2) for style in styles.values()]
                fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,.995),ncol=5,frameon=False,fontsize=8,columnspacing=1.3,handlelength=1.7)
                prev.save(fig, f"{name2}_d{d}")
    (OUT / "render_manifest.json").write_text(json.dumps({
        "source_blob": SOURCE_BLOB, "cells": len(index), "figures": 6 if log_only else 12,
        "palette": palette, "same_plot_scales": False, "total_elapsed_log_limits_ms": TOTAL_LOG_LIMITS, "beta_and_forecast_verified": True,
        "hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name != "render_manifest.json"}
    }, indent=2)+"\n", encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True, help="Local spectral-pls-reproducibility checkout")
    args = parser.parse_args()
    render(verify(args.source.resolve()))
    print("Verified 19,530 records and 630 medians; rendered 12 dashboards without benchmarking.")
