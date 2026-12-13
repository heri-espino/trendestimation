# Branch consolidation — 2026-12-11

Author requested that all PRs and branches be consolidated on main. PRs #176, #177 and #178 were merged normally. PR #174 conflicts with the newer beta-mixture manuscript: its 21 changed files are stored verbatim under `pr174/` (paths relative to the original repository root). Its original full tree remains available at the commit below. The active Part I TeX, PDF, experiment outputs, library source, tests, workflows, and docs are not overwritten by historical results or upstream packaging variants. This is an archival reconciliation, not a scientific revision, upstream release, or journal submission.

Every branch tip at this inventory is preserved through the main commit graph, either by normal merge ancestry or as an explicit archival merge parent. The table links immutable commits, replacing dependence on mutable branch names; checkout a commit or use `git show SHA:path` to recover exact original files. No numerical experiments rerun; source-matched historical PDFs retain their original provenance. Upstream-only packaging histories are archived, not applied to the research tree. Branches created or advanced after this inventory require a fresh audit.

| Original branch | Exact snapshot | Treatment |
|---|---|---|
| `editorial/csda-I-focused-revision` | [`e7e05007a160e6421301c29b55b0985cbf7eb105`](https://github.com/heri-espino/trendestimation/tree/e7e05007a160e6421301c29b55b0985cbf7eb105) | Existing main ancestry |
| `editorial/csda-I-publication-figure-2` | [`486675f8caa8ecf097a5c410d9e1e641a432f727`](https://github.com/heri-espino/trendestimation/tree/486675f8caa8ecf097a5c410d9e1e641a432f727) | Archival merge parent |
| `paper/csda-I-2-optimization` | [`1817bede4d27aebafb18612031eb8d4df8eb366c`](https://github.com/heri-espino/trendestimation/tree/1817bede4d27aebafb18612031eb8d4df8eb366c) | Existing main ancestry |
| `research/csda-I-beta-experiment005` | [`c8e9244907e7b67e8d5fe17246dfb6c186218238`](https://github.com/heri-espino/trendestimation/tree/c8e9244907e7b67e8d5fe17246dfb6c186218238) | Existing main ancestry |
| `research/csda-I-experiment012-naive-inversion` | [`d520da7ffcf639a959a3ccb2db623dd410de25e8`](https://github.com/heri-espino/trendestimation/tree/d520da7ffcf639a959a3ccb2db623dd410de25e8) | Existing main ancestry |
| `results/csda-I-beta-pc08-48493396116-a1` | [`f7e3a08bfa626596e86886f10d9cf00e43e5697c`](https://github.com/heri-espino/trendestimation/tree/f7e3a08bfa626596e86886f10d9cf00e43e5697c) | Existing main ancestry |
| `results/csda-I-beta-pc08-48494941613-a1` | [`242ad5e9bdc06edfd2df259f75874a443eb5d31d`](https://github.com/heri-espino/trendestimation/tree/242ad5e9bdc06edfd2df259f75874a443eb5d31d) | Existing main ancestry |
| `results/csda-I-beta-pc08-48565976748-a1` | [`28a3dc64168697cc8fafcf2d7ff1899215faaf48`](https://github.com/heri-espino/trendestimation/tree/28a3dc64168697cc8fafcf2d7ff1899215faaf48) | Archival merge parent |
| `results/csda-I-editorial-pc08-48467407121-a1` | [`c864d422661b181717466afe495947956bbd0742`](https://github.com/heri-espino/trendestimation/tree/c864d422661b181717466afe495947956bbd0742) | Existing main ancestry |
| `results/csda-I-editorial-pc08-48467542993-a1` | [`99320b599be19b590b06a9bb059bef17362d1d54`](https://github.com/heri-espino/trendestimation/tree/99320b599be19b590b06a9bb059bef17362d1d54) | Archival merge parent |
| `results/csda-I-editorial-pc08-48489320535-a1` | [`e7e05007a160e6421301c29b55b0985cbf7eb105`](https://github.com/heri-espino/trendestimation/tree/e7e05007a160e6421301c29b55b0985cbf7eb105) | Existing main ancestry |
| `results/csda-I-experiment008-pc08-48681215412-a1` | [`24e1d367e852bed38d58e25c3033a8938f462394`](https://github.com/heri-espino/trendestimation/tree/24e1d367e852bed38d58e25c3033a8938f462394) | Existing main ancestry |
| `results/csda-I-experiment008-pc08-48682477314-a1` | [`dda01459d0061600e7acef4a891f327ef6ccd263`](https://github.com/heri-espino/trendestimation/tree/dda01459d0061600e7acef4a891f327ef6ccd263) | Existing main ancestry |
| `results/csda-I-experiment009-pc08-48686534835-a1` | [`2d5fd4f9111be052efc599ddf50c79b996a8c618`](https://github.com/heri-espino/trendestimation/tree/2d5fd4f9111be052efc599ddf50c79b996a8c618) | Archival merge parent |
| `results/csda-I-experiment010-pc08-48827732651-a1` | [`ab2e0be8369532b86070d6de680b6571bc412019`](https://github.com/heri-espino/trendestimation/tree/ab2e0be8369532b86070d6de680b6571bc412019) | Existing main ancestry |
| `results/csda-I-experiment010-pc08-48828225697-a1` | [`7afc3618c1fa73cfba5921b6762f90130e06d1ad`](https://github.com/heri-espino/trendestimation/tree/7afc3618c1fa73cfba5921b6762f90130e06d1ad) | Existing main ancestry |
| `results/csda-I-experiment011-pc08-48830982532-a1` | [`35aee88572b96b8d02ddc2eaf94b2c1823037945`](https://github.com/heri-espino/trendestimation/tree/35aee88572b96b8d02ddc2eaf94b2c1823037945) | Existing main ancestry |
| `results/csda-I-experiment011-pc08-48831224943-a1` | [`2ec3b8a43a262fc3450d4eb72e573ef9ff423e2f`](https://github.com/heri-espino/trendestimation/tree/2ec3b8a43a262fc3450d4eb72e573ef9ff423e2f) | Existing main ancestry |
| `results/csda-I-grid1000-pc08-48648430283-a1` | [`c16a4dc67e348dcf7d532567b978dd8d07dce57b`](https://github.com/heri-espino/trendestimation/tree/c16a4dc67e348dcf7d532567b978dd8d07dce57b) | Archival merge parent |
| `results/csda-I-publication-n512-pc08-48667606139-a1` | [`a1e3aee46ca67086f3547e0947840bef1b129005`](https://github.com/heri-espino/trendestimation/tree/a1e3aee46ca67086f3547e0947840bef1b129005) | Archival merge parent |
| `results/csda-I-publication-n512-pc08-48673036230-a1` | [`b5c8a058312ac5d44230e74f4d3b789214a6bebe`](https://github.com/heri-espino/trendestimation/tree/b5c8a058312ac5d44230e74f4d3b789214a6bebe) | Archival merge parent |
| `results/csda-I-publication-n512-pc08-48673114593-a1` | [`654d1a67346664b2bdc9f3d9c3fdd7a5d03d83c1`](https://github.com/heri-espino/trendestimation/tree/654d1a67346664b2bdc9f3d9c3fdd7a5d03d83c1) | Archival merge parent |
| `results/csda-I-publication-n512-pc08-48673251271-a1` | [`d7dd3569810db8488c7611eebe24ad1fe9dd8c9a`](https://github.com/heri-espino/trendestimation/tree/d7dd3569810db8488c7611eebe24ad1fe9dd8c9a) | Archival merge parent |
| `results/csda-I-publication-n512-pc08-48673409951-a1` | [`cda627629d8e82301a558ca043088a178ffe82d3`](https://github.com/heri-espino/trendestimation/tree/cda627629d8e82301a558ca043088a178ffe82d3) | Archival merge parent |
| `results/csda-I-publication-n512-pc08-48673884822-a1` | [`95e67766d0a8f3aa36fdb4b60b1c4bd36f1caea7`](https://github.com/heri-espino/trendestimation/tree/95e67766d0a8f3aa36fdb4b60b1c4bd36f1caea7) | Archival merge parent |
| `results/csda-I-publication-n512-pc08-48682139067-a1` | [`bd9ed7c6b504f6f689f5bc83b0d82f70531d85b0`](https://github.com/heri-espino/trendestimation/tree/bd9ed7c6b504f6f689f5bc83b0d82f70531d85b0) | Archival merge parent |
| `results/csda-I-right-only-pc08-48456469709-a1` | [`8a043d826e1c8fa9de0b4e91a80ae3039f00e95c`](https://github.com/heri-espino/trendestimation/tree/8a043d826e1c8fa9de0b4e91a80ae3039f00e95c) | Archival merge parent |
| `results/csda-I-right-only-pc08-48456634794-a1` | [`5236f6b2aec7dca61f13258f45d752ee7af87846`](https://github.com/heri-espino/trendestimation/tree/5236f6b2aec7dca61f13258f45d752ee7af87846) | Archival merge parent |
| `results/csda-I-right-only-pc08-48456745210-a1` | [`ce9ddd499ad80eecba5d9678912925a7f9350640`](https://github.com/heri-espino/trendestimation/tree/ce9ddd499ad80eecba5d9678912925a7f9350640) | Archival merge parent |
| `results/csda-I-right-only-pc08-48456870045-a1` | [`1f81724e741413edf9190e21e3d2b90dda665e4f`](https://github.com/heri-espino/trendestimation/tree/1f81724e741413edf9190e21e3d2b90dda665e4f) | Archival merge parent |
| `results/csda-I-right-only-pc08-48459411227-a1` | [`697f378e47c2871982a7420f124ae9ed47a7e37a`](https://github.com/heri-espino/trendestimation/tree/697f378e47c2871982a7420f124ae9ed47a7e37a) | Archival merge parent |
| `upstream/library-release-doi` | [`dab4aa085303ec88daa3d8447a02bb62d11c2bde`](https://github.com/heri-espino/trendestimation/tree/dab4aa085303ec88daa3d8447a02bb62d11c2bde) | Archival merge parent |
| `upstream/library-sync-002` | [`ce8b6ef85f62bc71e5916ebd7c1d323bc26bb90a`](https://github.com/heri-espino/trendestimation/tree/ce8b6ef85f62bc71e5916ebd7c1d323bc26bb90a) | Archival merge parent |

## Final consolidation — PR #180

PR #180 merged at [5cb1aa5cceaab2374eea834eb9c038a2f3bcea9c](https://github.com/heri-espino/trendestimation/commit/5cb1aa5cceaab2374eea834eb9c038a2f3bcea9c). The linear forecasting illustration was renumbered Experiment013, leaving Experiment012 for the inversion pilot and the completed five-backend PC08 benchmark. Source-matched PC08 publication files and PDF were retained verbatim. The latest additional branch tips (including the final PR resolution) are now ancestors of main:

| Former branch | Immutable snapshot |
|---|---|
| `research/csda-I-beta-experiment005` | [3826e392d1d65bb85da966470e78f1ff8ede29ec](https://github.com/heri-espino/trendestimation/tree/3826e392d1d65bb85da966470e78f1ff8ede29ec) |
| `research/csda-I-linear-experiment012` | [7f29fe6a946398c9f67f794a0718a3a049a7b52c](https://github.com/heri-espino/trendestimation/tree/7f29fe6a946398c9f67f794a0718a3a049a7b52c) |
| `results/csda-I-experiment012-pc08-48930036678-a1` | [5413258a42c832435b1d893a16a28a95f451868c](https://github.com/heri-espino/trendestimation/tree/5413258a42c832435b1d893a16a28a95f451868c) |

Main CI for the merge passed ([48933511551](https://github.com/heri-espino/trendestimation/actions/runs/48933511551)). Two exact-SHA, ancestry-checked cleanup runs succeeded: [48933658044](https://github.com/heri-espino/trendestimation/actions/runs/48933658044) deleted 33 branches, and [48933717922](https://github.com/heri-espino/trendestimation/actions/runs/48933717922) deleted the final branch after its CI and build finished. The temporary workflow was removed in `34e06678e2f045880eb91fe6e5819cbe40b02d5e`. The verified remote inventory was one branch (`main`) and zero open PRs. Older branch-name URLs may no longer resolve; use the immutable snapshots above and in the original inventory. No experiments were rerun in the cleanup, and the linear illustration still requires its full generated outputs before manuscript integration.

## Second consolidation — PRs #182 and #184 (2026-12-12)

Author requested another merge and branch cleanup. PR #182 (numerical narrative and float placement) merged at `a71623ca7e6f97654283cd52e05d7d2d0614419a`; PR #184 (Part I.2 development pilot) merged at `b602fb99622adf818f9f4ec6f1e29156123e9288`. Neither required conflict edits. The standalone Experiment012 technical note and historical float-review images were imported verbatim at `47689368a576f0a1c42cdd29f37a8d62a0ace248`. The Part I.2 pilot is developmental only; the full campaign and confirmation remain pending, and no new searches are authorized by consolidation. Part I's latest 14-page source-matched build was retained; removed display material remains in frozen experiment archives. No numerical reruns or submissions were undertaken.

Reviewed branch snapshots (immutable, preserved in main ancestry):

| Branch | Commit |
|---|---|
| `editorial/csda-I-float-placement` | [`d7e04709a96f2739342ff270ec795f1c847470bd`](https://github.com/heri-espino/trendestimation/tree/d7e04709a96f2739342ff270ec795f1c847470bd) |
| `editorial/csda-I-linear-final-figure` | [`2ba56c34a430b3394f6c4f38025d2e3b0528fb2f`](https://github.com/heri-espino/trendestimation/tree/2ba56c34a430b3394f6c4f38025d2e3b0528fb2f) |
| `notes/csda-I-experiment012` | [`79eea8b7bc290487eb3542c1270f635f5f0088a8`](https://github.com/heri-espino/trendestimation/tree/79eea8b7bc290487eb3542c1270f635f5f0088a8) |
| `notes/smoothness-inverse-rank-cases` | [`74b33c20714589b1cc1b92464f440e2397e8e871`](https://github.com/heri-espino/trendestimation/tree/74b33c20714589b1cc1b92464f440e2397e8e871) |
| `paper/csda-I-2-paired-landscapes` | [`924c6eb37253e746731452918df709f55adf4483`](https://github.com/heri-espino/trendestimation/tree/924c6eb37253e746731452918df709f55adf4483) |
| `results/csda-I-experiment013-pc08-48936446683-a1` | [`20670b45f7d9d67ddc486c78dec3305327e3ed97`](https://github.com/heri-espino/trendestimation/tree/20670b45f7d9d67ddc486c78dec3305327e3ed97) |
| `results/csda-I-float-placement-pc08-48942548925-a1` | [`29247a9f585fa3221bb32d31eefd487cd38954bb`](https://github.com/heri-espino/trendestimation/tree/29247a9f585fa3221bb32d31eefd487cd38954bb) |
| `results/csda-I-float-placement-pc08-48942902969-a1` | [`f90244a1c2f497ee417dc09dac1e9b88994e03bb`](https://github.com/heri-espino/trendestimation/tree/f90244a1c2f497ee417dc09dac1e9b88994e03bb) |
| `results/csda-I-float-placement-pc08-48945043820-a1` | [`9ca9ef6c4facb9327af65e9d3ad00403049c0b81`](https://github.com/heri-espino/trendestimation/tree/9ca9ef6c4facb9327af65e9d3ad00403049c0b81) |
| `results/csda-I-float-review-pc08-48942669609-a1` | [`ea4ff70071dd17bc8d5684c5cbae3f07b0a21be0`](https://github.com/heri-espino/trendestimation/tree/ea4ff70071dd17bc8d5684c5cbae3f07b0a21be0) |

Cleanup run [48945818844](https://github.com/heri-espino/trendestimation/actions/runs/48945818844) succeeded; all ten reviewed secondary branches were removed using exact-SHA leases, ancestry and active-work checks. The temporary workflow was removed at `e1b5fbb8d4dfca80aa25599a4e7e388ed3982f54`.


## 2026-12-13 — Part I CV/GCV/SURE consolidation

PR #187 merged normally at [`1a194b14b6d6612846e27403fb8f2c5a7210d753`](https://github.com/heri-espino/trendestimation/commit/1a194b14b6d6612846e27403fb8f2c5a7210d753). The final PDF on main is blob `9593a1abb8c25dbc32df5ea4b1b1b454b5de716f`, identical to the validated PC08 build. Each of the following 12 branch tips was verified to have zero commits ahead of main before retirement; the inventory-scoped cleanup verifies exact lightweight archive tags and uses ref leases. The independent draft PR #185 (`paper/csda-I-2-crossover-figures`, five unique commits) is expressly excluded. No scientific files changed in this cleanup.

| Branch | Exact commit |
|---|---|
| `editorial/csda-I-combined-benchmark` | [`9f99717488606140892a2053c428bce0157c4406`](https://github.com/heri-espino/trendestimation/tree/9f99717488606140892a2053c428bce0157c4406) |
| `editorial/csda-I-submission-review` | [`f4bcdd7373d5aa176985ba141b3be4247ac1d156`](https://github.com/heri-espino/trendestimation/tree/f4bcdd7373d5aa176985ba141b3be4247ac1d156) |
| `results/csda-I-combined-benchmark-pc08-49020236785-a1` | [`58330a75c7476676b28d6c6c93e2a3fcd50102c7`](https://github.com/heri-espino/trendestimation/tree/58330a75c7476676b28d6c6c93e2a3fcd50102c7) |
| `results/csda-I-combined-benchmark-pc08-49020413621-a1` | [`9313fa555cfc86c69fa3114a7f188e49c5d32380`](https://github.com/heri-espino/trendestimation/tree/9313fa555cfc86c69fa3114a7f188e49c5d32380) |
| `results/csda-I-dashboards-pc08-49036665434-a1` | [`8d78aa59f5460cedd0629a766e4b4d31ab929ea5`](https://github.com/heri-espino/trendestimation/tree/8d78aa59f5460cedd0629a766e4b4d31ab929ea5) |
| `results/csda-I-editorial-review-pc08-48951412336-a1` | [`d89bf129db3ab5c071c15ad4dead53f09df48ee1`](https://github.com/heri-espino/trendestimation/tree/d89bf129db3ab5c071c15ad4dead53f09df48ee1) |
| `results/csda-I-editorial-review-pc08-48951581060-a1` | [`e1f9696eb47756dfb1ded3e9c0b6450628e65cb4`](https://github.com/heri-espino/trendestimation/tree/e1f9696eb47756dfb1ded3e9c0b6450628e65cb4) |
| `results/csda-I-experiment014-data-49009516158-a1` | [`37fd03834917c9d1be81377c60fe8e8771277132`](https://github.com/heri-espino/trendestimation/tree/37fd03834917c9d1be81377c60fe8e8771277132) |
| `results/csda-I-experiment014-pc08-49009516158-a1` | [`fe405ee1b78d54af6b3110f3fc378c98a2d3ac88`](https://github.com/heri-espino/trendestimation/tree/fe405ee1b78d54af6b3110f3fc378c98a2d3ac88) |
| `results/csda-I-experiment015-data-49032804920-a1` | [`8412ef844c78117bc4658db86a25d64fb1d7dd61`](https://github.com/heri-espino/trendestimation/tree/8412ef844c78117bc4658db86a25d64fb1d7dd61) |
| `results/csda-I-experiment015-pc08-49032804920-a1` | [`4f625f4d7076127b8d46ab85a948c4c4bd05c679`](https://github.com/heri-espino/trendestimation/tree/4f625f4d7076127b8d46ab85a948c4c4bd05c679) |
| `results/csda-I-small-multiples-pc08-49032112751-a1` | [`89060cfe313e4d5dba8313e6abb6a0f44c24b914`](https://github.com/heri-espino/trendestimation/tree/89060cfe313e4d5dba8313e6abb6a0f44c24b914) |

Cleanup inventory: `notes/branch-cleanup-inventory-20261213.json`. The workflow artifact records actual deletion status; entries above are audited candidates, not a claim of completed deletion.
