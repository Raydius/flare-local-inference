# Retarget both fork bases to the current upstream tips for the Glimmer 1.5 move

Tier: 3
Type: feature

## Stated Requirements

- "I want to advance the rebase then to be optimal for glimmer 1.5 work"
- Not included: the Muse Glimmer 1.5 recipe itself — "advance the rebase then to be optimal for glimmer 1.5 work" (the move is the preparation; 1.5 recipe work is separate)

## Why

The in-flight base move is pinned at the 2026-12-18 targets (core `95002af7b`, recipes `c379b89a`), but upstream has shipped since: core gained 4 commits (tip `e6ec8ebc0`) and recipes 35 (tip `e9c79ae37`). Two of the new recipes commits rewrite code Glimmer's recipe loads experts through (`777727be3` #529 touches `hyperflare_recipes/components/moe.py` and `hyperflare_recipes/components/weights.py`, both in Glimmer's import closure), and core `e6ec8ebc0` (#1252) adds a preparation-time export gate (declared weights numeric, retained allocations rejected above 44 bits) that any Glimmer 1.5 recipe with persistent vision allocations must satisfy. Moving to the current tips now puts that fallout inside this move's baseline-vs-gate comparison instead of inside future Glimmer 1.5 work.

## What Changes

- Both replayed stacks advance from the 12-18 targets to the tips pinned at this move's start (currently core `e6ec8ebc0`, recipes `e9c79ae37`), by one `git rebase --onto` each per the recorded mid-replay advance rule (`openspec/lessons.md#upstream-moves-mid-replay-refreeze`).
- The in-flight core rebase (paused at `f789b74ee`, conflict in `helios/src/server/runtime/phase_tests.rs`) resumes rather than restarts; backup tags `backup/pre-rebase2-20261219-core` / `...-recipes` already exist.
- The recipes stack replays its 121 fork commits onto the new recipes tip, keeps the aliases-fit commit, and re-locks `pyproject.toml`/`uv.lock` at the new core tip commit.
- The pair is re-verified: image rebuilt from the replayed commits, baseline recorded at the new upstream targets in that image, gate run at the replayed tips, failing-ID sets identical (FORK.md steps 9–10).
- Record commits re-issued for the new base: README patch verdicts, FORK.md `base/current` rows, `docs/TODO.md` unrun checks.
- The move still stops at FORK.md step 11: `deploy` parked, no tag, no push, awaiting the operator's export-and-serve report (`openspec/specs/fork-base-move/spec.md` "A served export precedes the release").

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `fork-base-move` — ADDED requirement: a retarget during an unfinished move (upstream ships while a replay is in flight) advances the replayed stack by exactly one `--onto` move to the re-fetched tip, rebuilds every gate artifact from the final pair only, and re-records the baseline at the new targets; the earlier partial pass never counts.

## Impact

- Both fork worktrees `wt/rebase-xu2wlo` (core 218 replayed commits incl. the `atomic_spans` fit commit; recipes 121 + fit).
- `helios/src/server/runtime/phase_tests.rs`, `ignition/preparation/runtime_core_pb2.py` (generated; regenerable per `helios/manifest.md:626`), `helios/proto/runtime_core.proto` (fork fields 12/13 vs upstream field 5 — verified non-colliding), `flare-cli/src/main.rs`, `helios/src/runtime_core/memory.rs` and the other overlap sites below; recipes `hyperflare_recipes/components/weights.py`, qwen38 files, `tests/cli/` trio, `pyproject.toml`/`uv.lock`.
- Release image is built as `local/flare-ignition:0.7.7-r2` from the new pair; `0.7.7-r1` stays on disk naming the superseded 12-18 pair until the operator's step-12 decision; the running 0.7.6-export container stays untouched.

## Blast Radius

1. `helios/src/server/runtime/phase_tests.rs:19812` — live rebase conflict from upstream #1117's device-tiering rewrite; after taking upstream's side, 8 of 16 `RequestSpec {` literals lack the fork's `atomic_spans` field (first at 19812, then 19866, 20013, 20070, 20226, 20346, 20471, 20656; verified by block scan); replayed fork commit `f789b74ee` exists precisely to fit these literals.
2. `helios/manifest.md:626` — the pinned regeneration command for `ignition/preparation/runtime_core_pb2.py` (`protoc` v36.2); the generated file conflicted on each proto-touching fork commit during the resumed rebase (`7ffde221d`, `cfe437cd8`) and must be regenerated from the merged proto at every such stop, then verified byte-equal at the tip.
3. `helios/proto/runtime_core.proto:354` — upstream #1117's `bool replicated = 5;`; the fork stack adds fields `12`/`13` and messages `ImageEnvelopeTokens`/`WindowedPatchImageSettings` — numbers verified non-colliding against the merged file, re-verify after the move completes.
4. grepped `git diff --name-only 95002af7b..e6ec8ebc0` vs `95002af7b..wt/rebase-xu2wlo` — 19 overlap files as likely conflict sites: `flare-cli/src/main.rs`, `heliopause/src/python.rs`, `helios/build.rs`, `helios/model-contract.md`, `helios/proto/runtime_core.proto`, `helios/src/model/{capabilities,contract,testing}.rs`, `helios/src/runtime_core/{deployment_select,memory,protobuf}.rs`, `helios/src/scheduler.rs`, `helios/src/scheduler/diffusion.rs`, `helios/src/scheduler/tests.rs`, `helios/src/server/{diffusion_runtime,runtime}.rs`, `helios/src/server/runtime/phase_tests.rs`, `ignition/preparation/contract.py`, `ignition/preparation/runtime_core_pb2.py`.
5. grepped `git diff --name-only c379b89a..e9c79ae37` vs `c379b89a..wt/rebase-xu2wlo` (recipes) — 16 overlap files: `README.md`, `docs/TODO.txt`, `docs/model-preparation.md`, `docs/models/qwen38.md`, `hyperflare_recipes/components/weights.py`, `hyperflare_recipes/fixtures/varlen_attention.py`, `hyperflare_recipes/recipes/__init__.py`, `hyperflare_recipes/recipes/qwen38/{bootstrap,recipe}.py`, `hyperflare_recipes/recipes/qwen38_dense/decoder.py`, `pyproject.toml`, `tests/cli/{test_models,test_mtp_only,test_planning}.py`, `tests/preparation/test_frontend_metadata.py`, `tests/recipes/test_qwen38_binding_finalization.py`.
6. grepped 'from hyperflare_recipes.components.moe import' across ~/dev/hyperflare-recipes hyperflare_recipes/recipes/muse_spark/decoder.py — line 14 (`PreparedRoutedExperts`, `RouterScratch`); grepped 'from hyperflare_recipes.components.weights import' across the same repo hyperflare_recipes/recipes/muse_glimmer_nvfp4/weights.py — line 13 (`DirectWeightLoader`, `MLPWeights`). Both component files are rewritten by upstream `777727be3` (#529 W4A8 canonical_presplit fleet) inside Muse Glimmer's import closure; regression there must surface in the gate's recipes suites.
7. `heliopause/src/allocator.rs:36` (`WDDM_PORTABLE_ADDRESS_BITS: u32 = 44`) and `ignition/preparation/tensor_metadata.py:14` (`_NUMERIC_STORAGE`, upstream `e6ec8ebc0` #1252) — the new 44-bit retained-allocation rejection and numeric declared-weights stamp; a fresh Glimmer-class export with persistent vision allocations must pass it, and the CPU-only gate cannot prove exports, so the check lands on the operator's step-11 export (mitigated by `openspec/lessons.md#a-base-move-is-proven-by-a-served-export`).
8. `FORK.md:64` — `base/current` ref row (both forks) and the `backup/pre-rebase-<date>-*` tag convention that this advance adds to (`backup/pre-rebase2-20261219-*`, created before the resumed replay).
9. grepped 'run.sh baseline\|run.sh gate' across ~/fork-move-20261218/run.sh and 'flare-ignition' across ~/LocalApps/vllm-env/build/flare-ignition/build.sh — both found; the baseline/gate harness and image builder re-run on the new pair; the previous pass at `95002af7b`/`c379b89a` is superseded, never reused (`openspec/lessons.md#clean-merge-silently-drops-fork-edits` sweep and `comm` suite diffs re-run).
10. grepped `openspec/lessons.md` headings — consulted: `a-base-move-is-proven-by-a-served-export`, `judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `a-rebase-tests-only-the-target-the-owner-named`, `clean-merge-silently-drops-fork-edits`, `upstream-moves-mid-replay-refreeze`.
