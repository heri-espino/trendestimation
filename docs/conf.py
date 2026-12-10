"""Sphinx configuration for the trendestimation package website."""

project = "trendestimation"
author = "Heriberto Espino-Montelongo"
copyright = "2026, Heriberto Espino-Montelongo"
release = "0.1.0a0"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.mathjax",
    "sphinx.ext.viewcode",
    "sphinx.ext.githubpages",
    "sphinx_design",
    "sphinx_copybutton",
]

html_theme = "furo"
html_title = "trendestimation"
html_short_title = "trendestimation"
html_show_sphinx = False
html_static_path = ["_static"]
html_css_files = ["css/custom.css"]
html_js_files = ["js/reveal.js", "js/sidebar.js", "js/figure-zoom.js"]
html_favicon = "_static/favicon.svg"
html_theme_options = {
    "source_repository": "https://github.com/trendestimation/trendestimation/",
    "source_branch": "main",
    "source_directory": "docs/",
}

exclude_patterns = ["_build", ".DS_Store", "Thumbs.db"]
autodoc_typehints = "description"
autodoc_member_order = "bysource"
napoleon_google_docstring = True
napoleon_numpy_docstring = True

# NumPy-style docstrings contain external types and literal option/default
# descriptions, which are not local Python-domain cross-reference targets.
# Keep nitpicky checking for local API references and document links.
nitpick_ignore_regex = [
    (r"py:class", r"(numpy|matplotlib|scipy)\..+"),
    (r"py:class", r"(array_like|optional|default(?:\s*=|\s+).*)"),
    (r"py:class", r'\{?["\x27].*'),
]
