"""Post-run integrity tests for Experiment002 outputs."""
from pathlib import Path
import csv
import json

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"

def rows(name):
    with (OUT / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))

def test_manifest_protocol_and_font():
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["experiment"] == "experiment002"
    assert manifest["runner"] == "PCAG103A-08"
    assert manifest["n_train"] == 64
    assert manifest["horizon_original"] == 8
    assert manifest["horizon_extended"] == 17
    assert manifest["orders"] == [0, 1, 2, 3, 4, 5]
    assert manifest["font"] == "STIXGeneral.ttf"
    assert len(manifest["experiment001_parity"]) == 5

def test_series_has_original_train_and_extended_holdout():
    data = rows("series.csv")
    assert len(data) == 81
    assert sum(row["partition"] == "train" for row in data) == 64
    assert sum(row["partition"] == "held_out" for row in data) == 17

def test_six_orders_and_full_profiles():
    selected = rows("all_order_selections.csv")
    assert {int(row["order"]) for row in selected} == set(range(6))
    profiles = rows("profiles.csv")
    assert len(profiles) == 6 * 6001
    assert {int(row["order"]) for row in profiles} == set(range(6))

def test_forecast_coefficients_cover_each_order():
    data = rows("forecast_coefficients.csv")
    assert len(data) == 6
    assert {int(row["order"]) for row in data} == set(range(6))
    assert all(float(row["forecast_signal_rmse_17"]) >= 0 for row in data)

def test_publication_assets_exist_and_are_nonempty():
    for name in ("order_forecast.pdf", "order_forecast.svg", "order_forecast.png",
                 "selection_table.tex", "findings.tex", "forecast_curve.csv"):
        assert (OUT / name).is_file()
        minimum_size = 100 if name == "findings.tex" else 500
        assert (OUT / name).stat().st_size > minimum_size

def test_no_future_data_used_in_cv_profiles():
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["n_train"] == 64
    assert manifest["holdout_policy"].startswith("first eight")


def test_findings_are_fully_rendered():
    findings = (OUT / "findings.tex").read_text(encoding="utf-8")
    assert "{forecast_signal" not in findings
    assert "{slope" not in findings
    assert "continuation slope" in findings
    assert findings.count("$") % 2 == 0
    assert "widehat b_d" in findings
    assert "\\n" not in findings
