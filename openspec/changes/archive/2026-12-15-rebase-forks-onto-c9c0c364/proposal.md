# Move the core and recipe forks onto upstream c9c0c364 and prepare release v0.7.4-r1

Tier: 3
Type: feature

## Stated Requirements

- "help me rebase the fork to the latest upstream/main"

Assumed: the core target is `T` = `c9c0c364`, the `upstream/main` tip fetched 2026-12-15; "latest" means latest when the replay starts, so task 1.1 fetches again and re-freezes to the new tip if upstream has moved.
Assumed: the recipes fork moves in the same move to the latest upstream recipes `main`, `R2` = `58c86ad8` (2026-12-14), from its base `R1` = `8ce927aa`.
Assumed: the release is `v0.7.4-r1` in both forks, because `v0.7.4` is the newest upstream release tag merged into `c9c0c364`.
Assumed: the FlashInfer pin moves from `de3a55e7` to `F` = `03328b4a`, the `local-inference-lab/flashinfer` `main` tip and the last commit dated before `T`; upstream now floats both repositories on FlashInfer `main`, and the fork keeps an exact revision.
Assumed: the recipes fork keeps committing its `uv.lock`, although upstream stopped tracking it, because the image build reads the core commit from that lock.
Assumed: the fork's Muse Glimmer core code takes the form of its open upstream PR #229 (`fe137a2f`, one commit on `c9c0c364`): `WINDOWED_PATCH_IMAGE_PREPARATION = 12`, as the `muse-glimmer-serving` spec already requires, because upstream `#483` took tag 11. The Glimmer recipe moves to the `windowed_patch` settings, and Glimmer cores exported before the move must be exported again.
Assumed: `deploy` moves and `v0.7.4-r1` is tagged only after the operator reports that the exported cores serve; the agent starts no export and creates or edits no console profile.
Assumed: the move changes no requirement, so `fork-base-move`, `release-versioning` and `muse-glimmer-serving` govern it as written and this change carries no spec delta.

## Why

Upstream core moved 90 commits past the fork's base `86018cf1`, through the `v0.7.4` release, and upstream recipes moved 73 commits past `8ce927aa`. The range carries what the operator's DeepSeek-V4.1-Flash-1214 package is published for: the `-1214` checkpoint registration (recipes #428), the exclusive two-level offload swap (recipes #385), the offload-aware GDSF eviction (#979), Engram reader parallelism and coalesced offload copies (#924, #929). It also changes three things the fork depends on: upstream `#483` takes the image-profile tag 11 the fork's Glimmer cores use, `#943` and recipes #296 stop tracking `uv.lock`, and both repositories now float on FlashInfer `main`.

## What Changes

- Replay core `deploy` from `86018cf1` onto `c9c0c364` on the `wt/` branch of this worktree, following `FORK.md` steps 1–12 with backup tags, an upstream baseline at the target and a conflict log.
- Replay recipes `deploy` from `8ce927aa` onto `58c86ad8` in the same move, lock `ignition` at the final core commit and FlashInfer at `03328b4a`, and keep `uv.lock` tracked.
- **BREAKING (Glimmer cores):** replace the fork's tag-11 `MUSE_GLIMMER` profile with PR #229's tag-12 `WindowedPatch` profile, and port the Glimmer recipe to emit `windowed_patch` settings. A Glimmer core exported before the move must be exported again.
- Give every active `README.md` patch a verdict on the new base, each kept or adapted verdict resting on a probe that fails on unpatched upstream.
- Port upstream's `docs/TODO.txt` additions (17 core commits) into the fork's `docs/TODO.md`.
- Build the release image `local/flare-ignition:0.7.4-r1` from the gated commits and hand its tag to the operator.
- Record the move in both forks' `base/current`, `README.md` patch tables, the `FORK.md` base line and `docs/TODO.md`.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- none: the move changes no requirement (`.openspec.yaml`: `skip_specs: true`). `muse-glimmer-serving` already specifies the tag-12 `WindowedPatch` wire form that this move brings `deploy` to.

## Impact

- Core fork `Raydius/flare-local-inference`: branch `wt/rebase-0-7-4-a-7ldb`; 197 fork commits replay onto `c9c0c364`; `deploy` moves only after the operator's served report.
- Recipes fork `Raydius/hyperflare-recipes`: 110 fork commits replay onto `58c86ad8`; `pyproject.toml` and `uv.lock` re-pin the core commit and FlashInfer.
- FlashInfer: the pin moves `de3a55e7` → `03328b4a` (135 commits, `de3a55e7` is an ancestor).
- Image recipe `~/LocalApps/vllm-env/build/flare-ignition/`: baseline, gate and release builds; CPU-only test containers capped at 14 GiB; the agent uses no GPU.
- Served cores: Glimmer cores need a re-export on the new image; other served profiles keep their image digests until the operator re-points them.

## Blast Radius

1. grepped `git rev-list --left-right --count upstream/main...deploy` — 90 behind, 197 ahead, merge base `86018cf1` (2026-12-15).
2. grepped `git tag --list 'v*' --merged c9c0c364 --sort=-v:refname` — `v0.7.4` first, so the release is `v0.7.4-r1`.
3. grepped `git merge-tree --write-tree --name-only --merge-base=86018cf1 c9c0c364 deploy` — 15 conflicted paths: `docs/TODO.txt`, `docs/core-format-design.md`, `helios/model-contract.md`, `helios/proto/runtime_core.proto`, `helios/src/frontend/images/{conditioned,mod,packing,patch_merge,resize}.rs`, `helios/src/frontend/images/layouts/bracketed.rs`, `helios/src/model.rs`, `helios/src/model/contract.rs`, `helios/src/server/request.rs`, `ignition/preparation/runtime_core_pb2.py` and `ignition/registry.py`.
4. grepped the intersection of `git diff --name-only 86018cf1...c9c0c364` and `86018cf1...deploy` — 37 paths, adding to entry 3 `AGENTS.md`, `docs/{api,cli-design,orbit,packaging-and-release}.md`, `helios/src/model/{kani_proofs,packing,prompt,testing,tests}.rs`, `helios/src/runtime_core/{deployment_select,describe,protobuf}.rs`, four scheduler test modules, `ignition/cli/{bench,serve}.py`, `ignition/preparation/{aot,contract,rebuild_manifest}.py` and `tests/cli/test_unified_export.py`.
5. grepped `git show c9c0c364:helios/proto/runtime_core.proto` — `AREA_BUDGET_IMAGE_PREPARATION = 11` (line 526) and `ImageSettings.area_budget = 11` (line 666) take the numbers of the fork's `MUSE_GLIMMER_IMAGE_PREPARATION = 11` and `ImageSettings.muse_glimmer = 11` (helios/proto/runtime_core.proto:488 on `deploy`, and line 630), added by `7296b8af` (#483).
6. grepped `git show c9c0c364:helios/proto/runtime_core.proto` lines 575–586 — `FrontendContract` still ends at `image_tokens = 10`, so the fork's `block_end_marker = 11` stays free.
7. grepped `gh pr view 229 -R NVIDIA/hyperflare-inference` — open, mergeable, head `fe137a2f` whose parent is `c9c0c364`; it renumbers Glimmer to `WINDOWED_PATCH_IMAGE_PREPARATION = 12` (30 files, +3,084/−246).
8. grepped `openspec/specs/muse-glimmer-serving/spec.md:70` — requires tag 12 `WindowedPatch` and `WINDOWED_IMAGE_LAYOUT = 11`; `deploy` still carries the tag-11 `MuseGlimmer` form.
9. grepped `git -C ~/dev/hyperflare-recipes show deploy:hyperflare_recipes/recipes/muse_glimmer_nvfp4/frontend.py` — line 49 returns `{"muse_glimmer": {...}}` settings, which PR #229's `ignition/preparation/frontend.py:263-298` replaces with `windowed_patch` (`max_image_tokens`, `image_mean`, `image_std`, optional `envelope`).
10. grepped `git log --oneline 86018cf1..deploy -- helios/src/frontend/images/muse_glimmer.rs helios/proto/runtime_core.proto ignition/preparation/frontend.py` — fork commits `c3cec5cd`, `dd606676` (Glimmer) and `d8898e82` (Elephant-1 block mask) carry the fork's proto additions.
11. grepped `git grep -c 'RequestSpec {'` — 70 at `86018cf1`, 71 on `deploy`, 123 at `c9c0c364`; the fork's `atomic_spans` field (helios/src/scheduler.rs:164 on `deploy`) is absent upstream, so about 53 new literals merge cleanly and break the Helios build.
12. grepped `git diff 86018cf1 c9c0c364 -- pyproject.toml` — FlashInfer moves from `rev = "de3a55e7"` to `branch = "main"`, `nvidia-cutlass-dsl[cu13]==4.8.1` and an `nvidia-cublas==13.11.0.59` override are added; `torch` `2.14.1+cu132` and `triton` `3.8.0` in `ignition/runtime_patches/__init__.py:21-22` are unchanged.
13. grepped `git -C ~/dev/flashinfer log -1 --before=<T's commit time> origin/main` — `03328b4a` (2026-12-14), 135 commits past `de3a55e7`, which is its ancestor.
14. grepped `git show 8179da72` (#943) and recipes `4777ba3b` (#296) — both add `/uv.lock` to `.gitignore` and delete it, while the image recipe's `build.sh` (lines 25–32, in the console's `flare-ignition` build directory) reads the core commit from the recipes `uv.lock` and refuses a mismatch.
15. grepped `git merge-tree --write-tree --name-only --merge-base=8ce927aa 58c86ad8 deploy` in the recipes clone — 7 conflicted paths: `docs/TODO.txt`, `hyperflare_recipes/components/varlen_attention.py`, `hyperflare_recipes/parameters.py`, `hyperflare_recipes/recipes/qwen38/bootstrap.py`, `tests/cli/{test_draft_checkpoints,test_models}.py` and `uv.lock`.
16. grepped `git diff --diff-filter=RD --name-status` over both ranges — no renames; core deletes nine files (`helios/src/core/{derivation,inverse,synthesis}.rs`, the C RoCE proxy, two `helios/tests/actual_*` files, `flare/tests/packed_canonical_download.rs`, a workflow), none in `docs/`; recipes deletes `uv.lock` and a workflow. `FORK.md` step 4's split replay does not apply.
17. grepped `git log --oneline 86018cf1..c9c0c364 -- docs/TODO.txt` — 17 commits adding 88 lines to the file the fork renamed `docs/TODO.md`.
18. grepped `git log --oneline 8ce927aa..58c86ad8 -- hyperflare_recipes/recipes/qwen38` — 14 commits, including `5f5c3325` (#354, external draft resolution) and `dbb392ac` (#333, `--language-model-only`), under the fork's `--draft-model` and YaRN DFlash2 patches.
19. grepped `git log --oneline 8ce927aa..58c86ad8 -- hyperflare_recipes/recipes/muse_spark hyperflare_recipes/components/varlen_attention.py` — `5d9c1bba`, `5f5c3325`, `f682ea6c` and `19441bde` touch the module Glimmer borrows from and its conflicted attention component.
20. grepped `README.md:44-83` — 13 active patches need a verdict on the new base.

Lessons consulted: `openspec/lessons.md` entries `a-base-move-is-proven-by-a-served-export`, `judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `clean-merge-silently-drops-fork-edits`, `upstream-moves-mid-replay-refreeze` and `a-rebase-tests-only-the-target-the-owner-named`.
