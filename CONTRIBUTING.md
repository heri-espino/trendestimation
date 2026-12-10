# Contributing

Thank you for contributing to `trendestimation`. This repository
implements published finite-difference penalized least-squares trend
smoothing; see `SMCCA_REFOCUS.md` for the intended scientific and software
scope.

## Development setup

    python -m pip install -e ".[dev,docs,plot]"

## Before opening a pull request

    python -m ruff check src tests
    python -m pytest -q
    python -m sphinx -n -W --keep-going -b html docs build/site
    python -m build
    python -m twine check dist/*

Numerical changes should include independent reference calculations and
tests for nonzero reference means, exact boundary penalties, and relevant
difference orders. Update docstrings, the Sphinx documentation, and
`CHANGELOG.md` when public behavior changes.

## Scientific scope

The package provides PLS smoothing, classical smoothing-parameter criteria, numerical fit-only backends, and conditional trend extrapolation. Ordinary LOOCV is not rolling-origin validation.
Do not introduce forecast-optimal selection, forecast intervals, or
new research prototypes without separate scientific review; the existing direct spectral-weight module remains experimental.

## Branches and releases

Use a topic branch and submit a pull request. Do not push directly to
`main`. CI validates tests and documentation. Package publication and
public website deployment remain manual release steps requiring explicit
maintainer approval.
