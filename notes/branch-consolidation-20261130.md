# Branch consolidation — 2026-11-30

PR [#163](https://github.com/heri-espino/trendestimation/pull/163) was merged after full Python/docs CI and Windows PC08 manuscript verification. Main at audit: `3ea5e898ef95d854c95aabd6ebd2f14910f76b50`. No open PRs remained. No scientific experiment was rerun.

The [exact branch inventory](branch-consolidation-inventory.json) records all 242 non-main branch heads and associated PR history. It contains 137 historical results/artifact/backup refs, 89 exact merged development PR tips and 16 other development refs. The older or divergent drafts and results are historical snapshots, not a request to overwrite the current scientific manuscripts or code. They are preserved as lightweight tags with the **same names and commit SHAs** as the original branches, subject to verified execution of the cleanup workflow. Existing GitHub tree/blob links using the short ref name should resolve the identically named tag after deletion. Explicit `refs/heads/...` references must instead use `refs/tags/...` for archived refs. Use the SHA in the inventory for unequivocal reproducibility.

The workflow verifies each tag points at the original SHA before deletion, skips protected/open-PR/active-workflow/changed branches, and deletes using an atomic Git push with an explicit per-ref lease. It cannot delete unlisted new branches. The workflow logs and resulting remote refs, not this plan, establish what was actually removed. To recover a historical branch, use `git fetch origin --tags` followed by `git switch -c restored-name refs/tags/ORIGINAL_NAME`.

Canonical code, latest manuscript PDFs, source and current research documentation remain on main. Historic raw evidence and alternate versions remain reachable in Git, not duplicated into the main checkout. This distinction preserves provenance and avoids replacing more recent results with obsolete versions. No publication submission or author declaration is implied.


## Verified cleanup outcome (2026-12-10)

The original one-time cleanup workflow [#46553911436](https://github.com/heri-espino/trendestimation/actions/runs/46553911436) completed successfully. All 242 inventory branch refs are absent; their same-name lightweight tag refs remain. A subsequent inventory captured 70 branches created after the original audit. Cleanup workflow [#48443912239](https://github.com/heri-espino/trendestimation/actions/runs/48443912239) verified all 70 exact branch-tip tags and deleted all 70 refs using the script's atomic SHA-lease procedure. The repository now has only `main`, zero open PRs, and 314 tags. See [the December 10 cleanup report](branch-cleanup-20261210.md) and [the exact follow-up inventory](branch-cleanup-inventory-20261210.json).
