# Resolve PR #229 review findings and rebase Muse Glimmer PR pair

Tier: 2
Type: bug

## Stated Requirements

- "Help me resolve #229"
- "Rebase #229, fix Blocker #1 + #683 ImageProcessorSpec + cleanup + simplify items, and update companion recipes PR #109"
- "Capture as a radflow change (scaffold proposal, design, and tasks)"

## Root Cause

wrong-mental-model: `packing::windowed` assumed a single global maximum vision capacity (`config.contract.vision.patch_capacities.last()`) when padding `vision_cu_window_seqlens`, whereas `Inputs::new` validates each `GraphKind::Vision` graph's `ValueSource::ImageTensor` bindings against per-graph `tensor_layout(layout, &binding.tensor, graph.token_capacity)` (`helios/src/frontend/images/packing.rs:563`, `helios/src/model/packing.rs:82-91`, `helios/src/model/packing.rs:339-347`). A non-maximal Vision graph bound to its declared capacity therefore fails `Inputs::pack_vision` (`helios/src/model/packing.rs:374-380`) with `image tensor exceeds prepared graph capacity`.

## Blast Radius

1. `helios/src/frontend/images/packing.rs:70` — `tensor_layout` declares `(Int32, patches / 64 + 2)` per graph capacity; `packing::prepare` (`helios/src/frontend/images/packing.rs:94-110`) and `packing::windowed` (`helios/src/frontend/images/packing.rs:559-602`) must take and pad to `graph_capacity` instead of `patch_capacities.last()`.
2. `helios/src/model/packing.rs:339-355` — `Inputs::pack_vision` selects the Vision graph by `step.token_capacity` and is the production caller of `packing::prepare`; must pass `graph.tokens`.
3. `helios/src/frontend/images/padded_grid.rs:281` and `helios/src/model/tests.rs:1573` — grepped `packing::prepare` across `helios/`; these are the only two other callers (both test code) and must pass `graph_capacity`.
4. `helios/proto/runtime_core.proto:627-636`, `helios/src/frontend/images/mod.rs:384-393`, `helios/src/frontend/images/muse_glimmer.rs:27-63`, `helios/src/runtime_core/describe.rs:451-452`, `helios/src/runtime_core/protobuf.rs:204-210`, `ignition/preparation/runtime_core_pb2.py` — drop fixed-value `patch_size` and `merge_size` fields from `MuseGlimmerImageSettings` (constant `14` and `2` in `muse_glimmer::Processor`) and regenerate `runtime_core_pb2.py` (`7.36.1`).
5. `ignition/preparation/frontend.py:24-35`, `155-235` and `tests/preparation/test_frontend_spec.py:85-95` — migrate core `"muse_glimmer"` validation to upstream #683's `IMAGE_PROFILES` + `_validate_image_payload` contract (removing checkpoint-specific fields from core).
6. `helios/src/model/prompt.rs:53-58` and `helios/src/frontend/images/record.rs:27-40` — collapse identical `Bracketed | Windowed` match arm and guard `ProcessedImages::append` on `!images.cu_window_seqlens.is_empty()`.
7. `docs/TODO.txt:357-515` and `helios/tests/fixtures/templates/muse_glimmer_nvfp4/chat_template.patch.json:1` — revert the 160-line unrelated test inventory hunk on `pr/muse-glimmer` (resolving the merge conflict) and delete the unreferenced template patch fixture.
8. grepped `ImageProcessorSpec` across companion repo `local-inference-lab/hyperflare-recipes` (`pr/muse-glimmer-nvfp4` at `/home/rjdollete/models/.cache/glimmer-split/recipes`) — companion PR #109 must rebase onto latest `upstream/main` (`b4d815a7c`), migrate `muse_glimmer_nvfp4/frontend.py` to `ImageProcessorSpec` (with tokenizer token-ID agreement check for `<|patch|>`, `<|image_start|>`, `<|image_end|>` and `max_image_tokens=image["max_image_tokens"]`, omitting dropped `patch_size`/`merge_size`), resolve its 6 conflicting files, and keep `uv.lock` untouched.

## Why

Upstream PR [#229](https://github.com/NVIDIA/hyperflare-inference/pull/229) (`pr/muse-glimmer`) has merge conflicts with `upstream/main` (including PR #683's `ImageProcessorSpec` refactor in `ignition/preparation/frontend.py`), is under Autobot's 7-day conflict auto-close timer from `2026-12-07`, and carries a verified code blocker in `packing::windowed` alongside cleanup and simplification findings from the `2026-11-30` review. Its companion recipes PR [#109](https://github.com/local-inference-lab/hyperflare-recipes/pull/109) (`pr/muse-glimmer-nvfp4`) also has merge conflicts with `hyperflare-recipes` `main` and must adopt the recipe-owned `ImageProcessorSpec` and trimmed `MuseGlimmerImageSettings` wire payload.

Consulted lessons: `openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr`, `openspec/lessons.md#judge-a-patch-against-what-upstream-added-not-what-it-lacks`.

## What Changes

- Rebase `pr/muse-glimmer` onto current `upstream/main` (`31e273c80` or latest fetched tip) and re-review against updated `docs/design-review.md` (digest `f9a4`).
- Thread the selected Vision graph capacity (`graph.tokens` / `step.token_capacity`) from `Inputs::pack_vision` into `packing::prepare` and `packing::windowed`, pad `vision_cu_window_seqlens` to `graph_capacity / 64 + 2`, and add non-maximal capacity tests (`1024`, `4096` in `[1024, 4096, 16384]`).
- Migrate core `ignition/preparation/frontend.py` to upstream #683's `IMAGE_PROFILES` + `_validate_image_payload` for `"muse_glimmer"`, with unit tests in `tests/preparation/test_frontend_spec.py`.
- Drop fixed `patch_size` and `merge_size` wire fields from `MuseGlimmerImageSettings` before tags freeze (`const PATCH = 14`, `const MERGE = 2` in `muse_glimmer.rs`), regenerate `ignition/preparation/runtime_core_pb2.py` with `protoc` `36.1`, collapse `Bracketed | Windowed` in `prompt.rs`, and guard `ProcessedImages::append` in `record.rs`.
- Revert the unrelated 160-line `docs/TODO.txt` hunk and remove the unused `helios/tests/fixtures/templates/muse_glimmer_nvfp4/chat_template.patch.json` fixture.
- Rebase companion `pr/muse-glimmer-nvfp4` in `local-inference-lab/hyperflare-recipes` onto current `upstream/main`, move Muse Glimmer's `ImageProcessorSpec` + tokenizer token-ID agreement check there, update its tests, keep `uv.lock` untouched, run baseline-relative CPU validation for both PRs, and update both PR descriptions and comments (leaving owner sign-off on `GraphKind::Vision`, wire tag-11 coordination with `#483`, and `#74` single-checkpoint ruling explicit).

## Capabilities

### New Capabilities

### Modified Capabilities

- `muse-glimmer-serving`: Require `Windowed` vision packing to pad `vision_cu_window_seqlens` to the selected graph's `token_capacity / 64 + 2` rather than global max capacity, shrink `MuseGlimmerImageSettings` to variable fields only, and move Muse Glimmer checkpoint metadata + tokenizer token-ID agreement validation into a recipe-owned `ImageProcessorSpec`.

## Impact

- Runtime PR branch `pr/muse-glimmer` (`NVIDIA/hyperflare-inference#229`): `helios/proto/runtime_core.proto`, `helios/src/frontend/images/{mod,muse_glimmer,packing,padded_grid,record}.rs`, `helios/src/model/{packing,prompt,tests}.rs`, `helios/src/runtime_core/{describe,protobuf}.rs`, `ignition/preparation/{frontend.py,runtime_core_pb2.py}`, `tests/preparation/test_frontend_spec.py`; drops `docs/TODO.txt` and `helios/tests/fixtures/templates/muse_glimmer_nvfp4/chat_template.patch.json`.
- Companion recipes PR branch `pr/muse-glimmer-nvfp4` (`local-inference-lab/hyperflare-recipes#109`): `hyperflare_recipes/components/image_specs.py` (or `muse_glimmer_nvfp4/frontend.py`), `hyperflare_recipes/recipes/__init__.py`, `hyperflare_recipes/recipes/muse_spark/contract.py`, `tests/cli/{test_models,test_planning}.py`, `tests/preparation/test_frontend_metadata.py`, `tests/frontend/test_muse_glimmer.py`, `docs/TODO.txt`, `docs/model-preparation.md`.
- Wire compatibility: **BREAKING** only for pre-merge development cores built from the earlier `MuseGlimmerImageSettings` schema (tags `1`/`2` removed before merge); zero impact on released upstream cores.
