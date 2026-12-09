"""Post-run mathematical and integrity tests for Experiment003."""
from pathlib import Path
import csv
import json

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"


def rows(name):
    with (OUT / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def test_manifest_degree_mapping_horizon_and_font():
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["experiment"] == "experiment003"
    assert manifest["runner"] == "PCAG103A-08"
    assert manifest["n_train"] == 64
    assert manifest["forecast_horizon"] == 7
    assert manifest["x_axis_max"] == 7.0
    assert manifest["polynomial_degrees"] == list(range(6))
    assert manifest["pls_difference_orders"] == list(range(1, 7))
    assert manifest["font"] == "STIXGeneral.ttf"
    assert manifest["forecast_method"] == "endpoint_anchored_local_polynomial"


def test_series_preserves_training_and_has_seven_future_points():
    data = rows("series.csv")
    assert len(data) == 71
    assert sum(row["partition"] == "train" for row in data) == 64
    assert sum(row["partition"] == "held_out" for row in data) == 7
    x = np.array([float(row["x"]) for row in data])
    assert np.isclose(x[-1], 70 * 2 * np.pi / 63)
    assert x[-1] < 7.0


def test_all_six_degree_profiles_and_selections_exist():
    selected = rows("all_order_selections.csv")
    cv = [row for row in selected if row["criterion"] == "CV"]
    assert {int(row["degree"]) for row in cv} == set(range(6))
    assert {int(row["difference_order"]) for row in cv} == set(range(1, 7))
    profiles = rows("profiles.csv")
    assert len(profiles) == 6 * 6001
    assert {int(row["polynomial_degree"]) for row in profiles} == set(range(6))


def test_maximum_smoothness_fits_have_the_requested_polynomial_degrees():
    data = rows("max_smoothness_fits.csv")
    assert len(data) == 64
    for p in range(6):
        values = np.array([float(row[f"p{p}_limit"]) for row in data])
        scale = max(1.0, float(np.max(np.abs(values))))
        assert np.max(np.abs(np.diff(values, n=p + 1))) < 2e-8 * scale
        if p == 0:
            assert np.ptp(values) < 2e-8 * scale


def test_forecasts_are_exactly_the_requested_polynomial_degrees():
    data = rows("fits_forecasts.csv")
    heldout = [row for row in data if row["partition"] == "held_out"]
    assert len(heldout) == 7
    for p in range(6):
        values = np.array([float(row[f"p{p}_CV"]) for row in heldout])
        scale = max(1.0, float(np.max(np.abs(values))))
        assert np.max(np.abs(np.diff(values, n=p + 1))) < 2e-7 * scale
        if p == 0:
            assert np.ptp(values) < 2e-8 * scale


def test_coefficient_table_and_finite_cv_profile():
    coefficients = rows("forecast_coefficients.csv")
    assert len(coefficients) == 6
    for row in coefficients:
        p = int(row["polynomial_degree"])
        assert int(row["difference_order"]) == p + 1
        assert float(row["coefficient_norm"]) >= 0
        for j in range(p + 1, 6):
            assert float(row[f"c{j}"]) == 0.0
    profiles = rows("profiles.csv")
    p0 = [float(row["CV"]) for row in profiles if int(row["polynomial_degree"]) == 0]
    assert np.ptp(np.asarray(p0)) > 1e-8


def test_publication_assets_are_present():
    for name in (
        "order_forecast.pdf", "order_forecast.svg", "order_forecast.png",
        "selection_table.tex", "findings.tex", "forecast_curve.csv",
        "forecast_coefficients.csv", "max_smoothness_fits.csv", "manifest.json",
    ):
        path = OUT / name
        assert path.is_file()
        assert path.stat().st_size > 100


def test_findings_and_table_explain_the_two_orders():
    findings = (OUT / "findings.tex").read_text(encoding="utf-8")
    table = (OUT / "selection_table.tex").read_text(encoding="utf-8")
    assert "polynomial degree" in findings
    assert "difference order" in findings
    assert "coefficient" in findings
    assert "$p$" in table and "$q$" in table
    assert "degree $p$" in table
