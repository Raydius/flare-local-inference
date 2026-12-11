# Rebase PR #229 onto upstream/main, rename to structural WindowedPatch ABI, and fix CPU review items

Tier: 2 — mechanical structural rename across existing PR #229 image-profile sites plus targeted CPU bugfix and rebase
Type: bug

## Stated Requirements

- "Review PR #229 and determine how best to address it"
- "Rebase #229 and fix CPU items first, then ping @lukealonso"
- "Proactively rename to structural names (WINDOWED_PATCH_*) and decouple envelope strings now"

## Root Cause

missing-edge-case: `Processor::geometry()` computes four `(floor|ceil)` grid candidates and filters them by `(gh * gw) as f64 <= max_tokens`, but its fallback `best.unwrap_or(((ideal_h.round_ties_even() as u64).max(1), (ideal_w.round_ties_even() as u64).max(1)))` returns a grid without re-checking `grid_h * grid_w <= self.max_image_tokens` when all candidates are filtered out on extreme aspect ratios (`helios/src/frontend/images/muse_glimmer.rs:85-102`).

## Blast Radius

1. `helios/proto/runtime_core.proto:488,627,630-637` — rename `MUSE_GLIMMER_IMAGE_PREPARATION = 11`, `ImageSettings.muse_glimmer = 11`, and `MuseGlimmerImageSettings` to `WINDOWED_PATCH_IMAGE_PREPARATION = 11`, `ImageSettings.windowed_patch = 11`, and `WindowedPatchImageSettings`, dropping `image_token` (redundant with mandatory `FrontendContract.image_tokens.feature_token` at `helios/src/model/contract.rs:566`) and making `start_token` and `end_token` paired `optional string` fields; regenerate `ignition/preparation/runtime_core_pb2.py` with `protoc 36.1`.
2. `helios/src/model/contract.rs:69` — resolve the merge conflict with `upstream/main` (`1204b6d1`) and rename `ImagePreparationKind::MuseGlimmer` to `ImagePreparationKind::WindowedPatch` (keeping `ImageLayoutKind::Windowed = 11`).
3. `helios/src/frontend/images/muse_glimmer.rs:1-595` — rename to `helios/src/frontend/images/windowed_patch.rs`, enforce `grid_h * grid_w <= self.max_image_tokens` after `best.unwrap_or(...)` (`:95-102`), support all-or-none optional envelope strings in `Processor::load` (`:38-60`), add zero-allocation `matches_window_plan()` alongside `window_plan()` (`:226-251`), make `windows()` return `Option<usize>` (`:221-223`), and change `if !python.is_file() { return; }` to `assert!(python.is_file(), ...)` in the `#[ignore]` reference test (`:560-563`).
4. `helios/src/frontend/images/mod.rs:18,242,310,337,384-391,405,441-443,914,929,949,970` — rename `mod muse_glimmer`, `ImageSettings::MuseGlimmer`, `MuseGlimmerImageSettings`, and `Profile::MuseGlimmer` to `windowed_patch` / `WindowedPatch` / `WindowedPatchImageSettings`, and expose a structural `resolve_envelope(&self, frontend)` helper for span-less bracketed layouts.
5. `helios/src/frontend/images/layouts/bracketed.rs:18-94`, `helios/src/frontend/images/patch_merge.rs:10-128`, `helios/src/model/prompt.rs:53-57,428,448`, `helios/src/server/config.rs:364-384`, and `helios/src/model/tests.rs:1571-1584` — pass `config.contract.frontend.image_tokens.as_ref()` into `layouts::bracketed::prepare_input` for single-pass expansion (using `FrontendContract.image_tokens` when `span.is_some()` and recording `PromptData.spans`, or resolving paired optional `WindowedPatch` `start_token`/`end_token` against `feature_token` / legacy `PatchMerge` when `span.is_none()`), enforce `span.is_some() ^ envelope_strings.is_some()` and distinct single-token resolution at bootstrap, and update `model/tests.rs` fixtures.
6. `helios/src/frontend/images/conditioned.rs:203,217,224-230,377,418,439,611,917` — replace `window_plan(&self.geometry)` allocation on cache hits with zero-allocation `windowed_patch::matches_window_plan(&self.geometry, &images.cu_window_seqlens, &images.reverse_index)` and update profile/test names.
7. `helios/src/frontend/images/packing.rs:593,609,646-695` and `helios/src/model/packing.rs:344-405` (plus the `pr/muse-glimmer` unit test module at the end of `helios/src/model/packing.rs` in the PR worktree) — handle fallible `windowed_patch::windows(...) -> Option<usize>` in `packing::windowed` and update test fixtures to `WindowedPatch`.
8. `helios/src/runtime_core/protobuf.rs:203-207,979-1055` and `helios/src/runtime_core/describe.rs:613-615` — map `WindowedPatchImageSettings` (omitting `None` envelope strings) and `"windowed_patch"` wire/describe JSON, updating round-trip tests to cover both omitted and present optional envelope strings.
9. `ignition/preparation/frontend.py:36,224-248` and `tests/preparation/test_frontend_spec.py:102,117-143` — rename `"muse_glimmer"` to `"windowed_patch"` in `IMAGE_PROFILES` and `_validate_image_payload`, allowing either `{max_image_tokens, image_mean, image_std}` or those three plus paired nonempty distinct `{start_token, end_token}` (all-or-none, no `image_token`).
10. `helios/model-contract.md:241-260` — update the `runtime_core.proto` enum line range and document `WINDOWED_IMAGE_LAYOUT` and `WINDOWED_PATCH_IMAGE_PREPARATION`.
11. grepped `muse_glimmer|MuseGlimmer|Muse Glimmer` across `/home/rjdollete/models/.cache/glimmer-split/core` (excluding generated `runtime_core_pb2.py`) — all 10 affected sites above are covered; no further runtime sites exist. Companion `local-inference-lab/hyperflare-recipes#109` is intentionally left untouched until `@lukealonso` confirms the structural ABI and tag ordering.

## Why

Upstream PR [`NVIDIA/hyperflare-inference#229`](https://github.com/NVIDIA/hyperflare-inference/pull/229) (`pr/muse-glimmer`, head `a4ef92cb`) currently has merge conflicts with `upstream/main` (`1204b6d1`), carries one verified `max_image_tokens` fallback bypass bug, allocates ~130 KiB per cache hit in `valid_processed`, has three review nits plus module-filtered rather than full-crate CPU tests, and still uses model-named `MUSE_GLIMMER_*` wire identifiers after PR `#483` established a pre-freeze requirement for structural ABI names and decoupled envelope tokens. Rebasing and landing all CPU-side fixes and structural renames first lets `@lukealonso` review a clean, conflict-free PR for `GraphKind::Vision` contract sign-off before any SM120 GPU export runs.

Consulted lessons: `openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr`, `openspec/lessons.md#judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `openspec/lessons.md#upstream-moves-mid-replay-refreeze`.

## What Changes

- Rebase `pr/muse-glimmer` in `/home/rjdollete/models/.cache/glimmer-split/core` onto current `upstream/main` (`1204b6d1`), align `/home/rjdollete/models/.cache/glimmer-split/core-base` to `1204b6d1`, and re-review against `1204b6d1:docs/design-review.md` (digest `467e`).
- Rename `MUSE_GLIMMER_IMAGE_PREPARATION` / `MuseGlimmerImageSettings` / `"muse_glimmer"` / `muse_glimmer.rs` to `WINDOWED_PATCH_IMAGE_PREPARATION` / `WindowedPatchImageSettings` / `"windowed_patch"` / `windowed_patch.rs`, keeping wire tag `11` (pending `#483` merge-order coordination) and `WINDOWED_IMAGE_LAYOUT = 11`.
- Decouple envelope token strings from pixel preparation by dropping redundant `image_token` (always present as `FrontendContract.image_tokens.feature_token`), making `start_token` and `end_token` paired optional fields on `WindowedPatchImageSettings`, enforcing `span.is_some() ^ envelope_strings.is_some()` at bootstrap, and expanding in a single pass inside `layouts::bracketed::prepare_input`.
- Fix the `max_image_tokens` bypass in `windowed_patch::Processor::geometry()` after `best.unwrap_or(...)`, replace `window_plan()` allocation in `conditioned.rs::valid_processed` with zero-allocation `matches_window_plan()`, make `windows()` fallible (`Option<usize>`), tighten the `#[ignore]` parity test venv assertion, and update `helios/model-contract.md`.
- Run unfiltered baseline-relative CPU validation (`helios` with `runtime-core,server`, `heliopause`, and `pytest tests/preparation tests/cli`), push the updated `pr/muse-glimmer` branch, refresh PR `#229`'s description, and post a non-backticked `@lukealonso` comment answering the Extension Test for `GraphKind::Vision` contract sign-off.

## Capabilities

### New Capabilities

### Modified Capabilities

- `muse-glimmer-serving`: Rename the Muse Glimmer wire image preparation profile to the structural `WINDOWED_PATCH_IMAGE_PREPARATION` / `WindowedPatchImageSettings` / `"windowed_patch"` ABI (dropping `image_token`, keeping paired optional `start_token`/`end_token`), expand bracketed prompts in a single pass from `FrontendContract.image_tokens` when `span.is_some()` or paired envelope strings when `span.is_none()`, enforce `max_image_tokens` on the `geometry()` fallback path, and validate cached window plans without heap allocation.

## Impact

- Upstream PR branch `pr/muse-glimmer` (`NVIDIA/hyperflare-inference#229`, worktree `/home/rjdollete/models/.cache/glimmer-split/core`): 25 files (renaming `muse_glimmer.rs` → `windowed_patch.rs`, plus `helios/model-contract.md` and `layouts/bracketed.rs`).
- Wire compatibility: **BREAKING** only for pre-merge local development cores built from earlier `MuseGlimmerImageSettings` schema; zero impact on released upstream cores. Companion PR `local-inference-lab/hyperflare-recipes#109` will switch its spec profile string from `"muse_glimmer"` to `"windowed_patch"` after `@lukealonso` confirms the ABI and tag ordering.
