# Release procedure

Canonical repository: https://github.com/trendestimation/trendestimation

Initial public alpha: 0.1.0a0; tag v0.1.0a0. Keep the version consistent in
pyproject.toml, src/trendestimation/__init__.py, docs/conf.py and CITATION.cff.
Do not create the release from the research fork. Do not claim a DOI or a
published distribution until the corresponding service confirms it.

## 1. Validation

Review authorship and MIT license. Check package-name availability at PyPI.
Merge only a reviewed PR after all CI jobs pass, including Linux Python
3.10–3.13, Windows and macOS smoke/test jobs, strict Sphinx and distributions.
Inspect the documentation preview and built wheel/source archive. The optional CHOLMOD job uses a real SuiteSparse-enabled environment; the
ordinary test suite also covers both adapters and absence of the dependency.

## 2. Account configuration

- Zenodo: authorize GitHub OAuth access to the trendestimation organization,
  sync repositories, enable trendestimation/trendestimation, not the fork.
- PyPI: https://pypi.org/manage/account/publishing/ — configure a pending
  GitHub Trusted Publisher if this is a new project (or an existing
  publisher if already owned). Project: trendestimation. Owner:
  trendestimation. Repository: trendestimation. Workflow: publish-pypi.yml.
  Environment: pypi. Configure the GitHub pypi environment to restrict
  deployments to main and require review where available. Do not use tokens
  or store credentials in the repository.
- Pages: repository Settings > Pages > Source > GitHub Actions.

## 3. Archive and publish

After CI is green on main and Zenodo is enabled, create a GitHub release
tag v0.1.0a0 at the validated commit. Title: trendestimation v0.1.0a0 —
Initial public alpha. Mark as pre-release, not draft. Summarize capabilities
and limitations using CHANGELOG.md. Verify Zenodo receives the event and
publishes the software record; review creator, license and version.

Manually run the Publish tagged release to PyPI workflow on main with the
tag as input. It builds, checks and smoke-tests the same tagged source
before OIDC upload. Verify installation in a clean environment:
python -m pip install "trendestimation==0.1.0a0"

Manually run Deploy public documentation on main. Confirm the live site
and package pages work. Do not edit or reuse the published tag.

## 4. DOI follow-up

The first alpha was released on 2026-12-10 UTC and assigned version DOI
https://doi.org/10.5281/zenodo.25036047. The concept DOI must be verified separately before adding it.
When preparing a subsequent release, remove the previous version-specific
DOI and release date from CITATION.cff until the new archive is assigned.
Retain historical version-specific citations with explicit version labels.

Use the Zenodo concept DOI for the repository README badge and general
software citation; use the version DOI for reproducible publications.
Update citation metadata, README and website via a follow-up PR. Do not
pretend the DOI was in the already archived version. The next version
will carry the updated citation metadata.

Official guidance:
- https://help.zenodo.org/docs/vcs/
- https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
