"""Regression checks for the package's Furo documentation theme."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CSS = DOCS / "_static" / "css" / "custom.css"


def test_site_uses_the_single_navy_brand_token():
    stylesheet = CSS.read_text(encoding="utf-8")
    assert "--te-brand: #003A70;" in stylesheet
    assert "prefers-reduced-motion: reduce" in stylesheet
    assert ".te-hero" in stylesheet
    assert ".te-feature-grid" in stylesheet


def test_sphinx_loads_brand_assets_and_official_source_links():
    conf = (DOCS / "conf.py").read_text(encoding="utf-8")
    assert 'html_theme = "furo"' in conf
    assert 'html_css_files = ["css/custom.css"]' in conf
    assert 'html_js_files = ["js/reveal.js", "js/sidebar.js", "js/figure-zoom.js"]' in conf
    assert "https://github.com/trendestimation/trendestimation/" in conf


def test_landing_page_links_only_to_shipped_documentation():
    landing = (DOCS / "index.rst").read_text(encoding="utf-8")
    for page in (
        "quickstart", "mathematics", "smoothness_coordinate",
        "smoothness_optimization", "likelihood", "api",
    ):
        assert f"   {page}\n" in landing
    assert "not a benchmark or empirical result" in landing


def test_favicon_uses_the_same_navy_brand():
    favicon = (DOCS / "_static" / "favicon.svg").read_text(encoding="utf-8")
    assert 'fill="#003A70"' in favicon
