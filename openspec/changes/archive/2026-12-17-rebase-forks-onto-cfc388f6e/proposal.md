# Move the core and recipe forks onto upstream cfc388f6e, add PR #1207 on top, and prepare release v0.7.5-r1

Tier: 3
Type: feature

## Stated Requirements

- "I want deploy to be up to date on its rebase with upstream/main and THEN i want the patch added (on top of other valid patches)"
- "Renumber Elephant-1 block_end_marker to FrontendContract field 12 (existing Elephant-1 cores will need re-export) and propose the Tier 3 v0.7.5-r1 base move with PR #1207 on top"
- "Upstream had a new 0.7.6 release while you were building. Rebase again."
- "Renumber Muse Glimmer WindowedPatch/Windowed to tags 13/12/13 (with spec delta + legacy tag-12 refusal test) and rebase onto v0.7.6 (b4f58df66) for v0.7.6-r1"

Assumed: the core target is re-frozen from `cfc388f6e` to `T` = `b4f58df66` (`v0.7.6`, 8 commits past `cfc388f6e`, 52 commits past `c9c0c3641`).
Assumed: the recipes fork target remains `R2` = `5baddad9` (0 new upstream recipes commits since the initial freeze), from its base `R1` = `58c86ad8`.
Assumed: the release is `v0.7.6-r1` in both forks, because `v0.7.6` (`b4f58df66`) is the newest upstream release tag merged into `upstream/main`.
Assumed: the FlashInfer pin remains `F` = `5a4d39ed` (0 new `local-inference-lab/flashinfer` commits before `b4f58df66`); `uv.lock` remains tracked in the recipes fork (`git add -f`) because `build.sh` reads the core commit from it.
Assumed: PR #1207 (`ac387611c`, local branch `pr/fix-kv-extend-embedding-double-count`) is cherry-picked directly onto the replayed core stack (zero conflict with `cfc388f6e..b4f58df66`) and recorded in `README.md`'s Active patches table.
Assumed: `deploy` moves and `v0.7.6-r1` is tagged only after the operator reports that the exported cores serve; the agent starts no export and creates or edits no console profile.
Assumed: `openspec/specs/muse-glimmer-serving/spec.md` receives a delta updating `WINDOWED_PATCH_IMAGE_PREPARATION = 13`, `ImageSettings.windowed_patch = 13`, and `WINDOWED_IMAGE_LAYOUT = 12`; `elephant-1-serving/spec.md` does not pin a Protobuf wire tag and needs no delta.

## Why

Upstream core moved 44 commits past `base/current` (`c9c0c3641`), past `v0.7.5`, and upstream recipes moved 61 commits past `58c86ad8`. The range delivers upstream `#1125` (deferred unified-memory Engram row-cache allocation and `EmbeddingHostMemory`), `#1060` (private anonymous mappings for local Engram RAM tables), `#1178` (zero-argument `flare run <CORE>` and shared serving policy engine), `#1019` (NVENC video generation), `#1140` (AR streaming TTS), `#1008` (async in-graph speculative grammar delivery), and recipes `#480` (resident CSF and `--offload-max-concurrency`). Upstream `#1140` claims `FrontendContract` field `11` (`SpeechFrontend speech = 11`), colliding with the fork's Elephant-1 `block_end_marker = 11`, which must be renumbered to field `12`. Rebasing first lets PR #1207 (`ac387611c`, fixing resident Engram double-counting during `--kv-cache-extend` on `cfc388f6e`) land cleanly on top of the up-to-date stack without carrying a throwaway pre-`#1125` backport.

## What Changes

- Replay core `deploy` (`65f53199b`) from `B` = `c9c0c3641` onto `T` = `cfc388f6e` on `wt/fork-kv-extend-embedding-fix` following `FORK.md` steps 1–12 with backup tags, a fresh upstream baseline at `T`/`R2`, and a conflict log.
- **BREAKING (Elephant-1 cores):** renumber `FrontendContract.block_end_marker` from field `11` to field `12` in `helios/proto/runtime_core.proto` so upstream `#1140`'s `SpeechFrontend speech = 11` keeps field `11`, regenerate `ignition/preparation/runtime_core_pb2.py` with `protoc` 36.1, and probe legacy tag-11 Elephant-1 core load behavior on the replayed tip. Elephant-1 cores exported before `v0.7.5-r1` must be exported again.
- Re-adapt `patch/01-generation-defaults`, `patch/03-context-and-chat-template`, and Elephant-1 `RequestSpec::atomic_spans` / `FrontendContract::block_end_marker` literals to `#1178` and the 44 upstream commits, and port upstream's `docs/TODO.txt` additions (33 lines across 4 commits) into `docs/TODO.md`.
- Cherry-pick PR #1207 (`ac387611c`, `pr/fix-kv-extend-embedding-double-count`) on top of the replayed core stack so resident embedding tables are counted once during `--kv-cache-extend` host-RAM sizing.
- Replay recipes `deploy` (`7dd9f465`) from `R1` = `58c86ad8` onto `R2` = `5baddad9` in the same move, keep upstream `pyproject.toml` `package-data` additions, lock `ignition` at the final core commit and FlashInfer at `F` = `5a4d39ed`, and keep `uv.lock` tracked.
- Give every active `README.md` patch (the 12 carried patches plus PR #1207) a verdict on the new base, each kept or adapted verdict resting on a probe that fails on unpatched upstream.
- Build the release image `local/flare-ignition:0.7.5-r1` from the gated commits plus record commits and hand its tag to the operator.

## Capabilities

### New Capabilities

- None

### Modified Capabilities

- `muse-glimmer-serving`: renumber `WINDOWED_PATCH_IMAGE_PREPARATION` (`12 -> 13`), `ImageSettings.windowed_patch` (`12 -> 13`), and `WINDOWED_IMAGE_LAYOUT` (`11 -> 12`) because upstream `v0.7.6` (`c158546b6`, `#1205`) claimed `MAX_SIDE_PATCH_MERGE_IMAGE_PREPARATION = 12`, `ImageSettings.max_side_patch_merge = 12`, and `ROW_BROKEN_IMAGE_LAYOUT = 11`. Pre-`v0.7.6-r1` Muse Glimmer and Elephant-1 cores must be re-exported on `v0.7.6-r1`.

## Impact

- Core fork `Raydius/flare-local-inference`: branch `wt/fork-kv-extend-embedding-fix`; 207 fork commits replay onto `cfc388f6e` plus PR #1207 (`ac387611c`); `deploy` moves only after the operator reports that exported cores serve.
- Recipes fork `Raydius/hyperflare-recipes`: 115 fork commits replay onto `5baddad9`; `pyproject.toml` and `uv.lock` re-pin the core commit and FlashInfer `5a4d39ed`.
- FlashInfer: pin moves `03328b4a` → `5a4d39ed` (56 commits, `03328b4a` is an ancestor).
- Image recipe `~/LocalApps/vllm-env/build/flare-ignition/`: gate and release builds; CPU-only test containers capped at 14 GiB; the agent uses no GPU.
- Served cores: pre-`v0.7.5-r1` Elephant-1 cores must be re-exported on `v0.7.5-r1` because `block_end_marker` moves from tag `11` to tag `12`; Muse Glimmer tags (`12`/`11`) remain free and unchanged.

## Blast Radius

1. grepped `git rev-list --left-right --count upstream/main...deploy` — 44 behind, 207 ahead, merge base `c9c0c3641` (`base/current`).
2. grepped `git tag --list 'v*' --merged upstream/main --sort=-v:refname` — `v0.7.5` first, so the release is `v0.7.5-r1`.
3. grepped `git merge-tree --write-tree --name-only --merge-base=base/current upstream/main deploy` — 17 conflicted paths: `docs/TODO.txt`, `docs/api.md`, `flare-cli/src/cli.rs`, `flare-cli/src/main.rs`, `helios/proto/runtime_core.proto`, `helios/src/model/capabilities.rs`, `helios/src/model/contract.rs`, `helios/src/model/kani_proofs.rs`, `helios/src/model/packing.rs`, `helios/src/model/testing.rs`, `helios/src/runtime_core/deployment_select.rs`, `helios/src/scheduler/diffusion.rs`, `helios/src/server/config.rs`, `helios/src/server/diffusion_runtime.rs`, `helios/src/server/runtime.rs`, `ignition/preparation/contract.py`, `ignition/preparation/runtime_core_pb2.py`.
4. grepped the intersection of `git diff --name-only base/current...upstream/main` and `git diff --name-only base/current...deploy` — 46 paths, including `AGENTS.md`, `docs/cli-design.md`, `docs/orbit.md`, `docs/packaging-and-release.md`, `heliopause/src/export/binding.rs`, `helios/src/cache/hash.rs`, `helios/src/model/tests.rs`, `helios/src/runtime_core/describe.rs`, `helios/src/runtime_core/protobuf.rs`, four scheduler test modules, `helios/src/server/request.rs`, `helios/src/server.rs`, `helios/src/server/runtime/phase_tests.rs`, `ignition/cli/preparation.py`, `ignition/cli/serve.py`, and `tests/cli/test_unified_export.py`.
5. `helios/proto/runtime_core.proto:591` (on `deploy`) vs `upstream/main:helios/proto/runtime_core.proto:608` — upstream `#1140` (`17ada3992`) claims `FrontendContract.speech = 11`, colliding with Elephant-1's `repeated uint32 block_end_marker = 11` (introduced in `d5cdbb4f3`); field `12` is free.
6. `helios/proto/runtime_core.proto:527`, `helios/proto/runtime_core.proto:541`, and `helios/proto/runtime_core.proto:673` (on `deploy`) — Muse Glimmer PR #229 tags (`WINDOWED_PATCH_IMAGE_PREPARATION = 12`, `WINDOWED_IMAGE_LAYOUT = 11`, `ImageSettings.windowed_patch = 12`) remain free on `cfc388f6e` (`upstream/main` ends at `AREA_BUDGET_IMAGE_PREPARATION = 11`, `CLASS_TOKEN_IMAGE_LAYOUT = 10`, `area_budget = 11`).
7. grepped `RequestSpec {` and `FrontendContract {` across `helios/` — `RequestSpec {` grew from 123 (`base/current`) / 124 (`deploy`) to 139 (`upstream/main`, +16 new literals needing `atomic_spans: Vec::new()`); `FrontendContract {` grew from 17 (`base/current`) / 19 (`deploy`) to 21 (`upstream/main`, +4 new literals needing `block_end_marker: Vec::new()`).
8. grepped `git diff --name-only base/current..deploy -- helios/src/runtime_core/memory.rs` — empty; PR #1207 (`ac387611c`, parent `cfc388f6e`, touching only `helios/src/runtime_core/memory.rs`) cherry-picks onto the replayed stack with zero conflicts.
9. grepped `git log --oneline base/current..upstream/main -- docs/TODO.txt` — 4 commits (`51b76bad7`, `9be7cf828`, `a8f43fb90`, `1b74ee78b`) adding 33 lines to the file the fork renamed `docs/TODO.md`.
10. grepped `git diff --diff-filter=RD --name-status base/current..upstream/main` in core and recipes — zero renames in either repo; recipes deletes `hyperflare_recipes/recipes/glm53/resume.py` (untouched by fork). `FORK.md` step 4's split replay does not apply.
11. grepped `git -C ~/dev/hyperflare-recipes merge-tree --write-tree --name-only --merge-base=base/current upstream/main deploy` — 9 conflicted paths (`docs/TODO.txt`, `docs/model-preparation.md`, `docs/models/qwen38.md`, `hyperflare_recipes/components/weights.py`, `hyperflare_recipes/recipes/__init__.py`, `hyperflare_recipes/recipes/qwen38/recipe.py`, `tests/cli/test_models.py`, `tests/cli/test_planning.py`, `tests/preparation/test_frontend_metadata.py`) and 22 intersecting paths across 61 upstream vs 115 fork commits.
12. grepped `git -C ~/dev/hyperflare-recipes diff base/current..upstream/main -- pyproject.toml` — upstream adds `"hyperflare_recipes.components" = ["csrc/*.cu"]` and `"hyperflare_recipes.recipes.ergo_parallax" = ["assets/*"]` in `package-data`.
13. grepped `git -C ~/dev/flashinfer log -1 --before=<T's commit time> origin/main` — `5a4d39ed` (2026-12-17), 56 commits past `03328b4a` (`merge-base --is-ancestor` is true).
14. `README.md:44-83` — 12 carried active patches plus new PR #1207 entry (13 total active patches + FlashInfer pin verification) require verdicts on `cfc388f6e` / `5baddad9`.

Lessons consulted: `openspec/lessons.md` entries `a-base-move-is-proven-by-a-served-export`, `judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `clean-merge-silently-drops-fork-edits`, `upstream-moves-mid-replay-refreeze`, and `a-rebase-tests-only-the-target-the-owner-named`.
