# Branch cleanup — 2026-12-10

## Result

The repository now has exactly one remote branch: `main`.

- Branches in the audited inventory: **70 non-main refs**
- Exact same-name lightweight archive tags created and verified: **70**
- Branch refs deleted using atomic pushes and exact-SHA leases: **70**
- Remaining remote branches: **1 (`main`)**
- Open pull requests: **0**
- Total tags after cleanup: **314** (including the 242 tags from the November 30 cleanup and two pre-existing tags)

The inventory is preserved in [`branch-cleanup-inventory-20261210.json`](branch-cleanup-inventory-20261210.json). The cleanup workflow's [run #48443912239](https://github.com/heri-espino/trendestimation/actions/runs/48443912239) completed successfully and reported `{"deleted": 70}`. The post-cleanup main CI [run #48443912295](https://github.com/heri-espino/trendestimation/actions/runs/48443912295) also passed.

## Safety and preservation

The cleanup reused the tested inventory-scoped implementation in `scripts/consolidate_branch_refs.py`. It verified every tag against the exact audited commit SHA before deletion, rechecked branch refs and active workflows, skipped protected/open-PR/active-workflow/changed refs, and deleted branches in atomic batches using explicit per-ref leases.

Historical experiment outputs, alternative manuscripts, documentation drafts, and publication-build branches were **not merged over current work**. Their exact branch tips remain recoverable through same-name tags. The November 30 inventory and its 242 archived refs remain unchanged.

## Pull-request integration

- [PR #169](https://github.com/heri-espino/trendestimation/pull/169), CSDA Part II: merged with a regular merge commit `aebc1040ffa2de2de31b1a34ce7e9ced7ff4a246`.
- [PR #173](https://github.com/heri-espino/trendestimation/pull/173), CSDA Part I declarations: merged with squash commit `0885e87477474bacf1554e2175e28085e31c36b5`.
- [PR #172](https://github.com/heri-espino/trendestimation/pull/172), superseded draft: closed without merging.

No numerical experiment was rerun as part of branch cleanup.

## Recovery

To restore any archived branch tip:

```bash
git fetch origin --tags
git switch -c restored-branch-name refs/tags/ORIGINAL_BRANCH_NAME
```

Use the exact branch name from `branch-cleanup-inventory-20261210.json`. The canonical development branch is `main`; create future work branches from the current mainline.
