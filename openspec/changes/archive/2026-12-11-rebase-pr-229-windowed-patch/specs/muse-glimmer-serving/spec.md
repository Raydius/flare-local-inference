## MODIFIED Requirements

### Requirement: Images follow the Glimmer image profile
The frontend SHALL resize each image to the integer patch grid (factor 28) under `max_image_tokens` (4096 for Muse Glimmer) closest to its aspect ratio—rejecting extreme aspect ratios whenever the fallback grid still exceeds `max_image_tokens`—resample with antialiased Lanczos, normalize with mean and std 0.5, emit patches `(temporal 2, channel, 14, 14)` in window order (32×32-patch cells, raster within a cell) with `cu_window_seqlens`, per-image `cu_seqlens`, a raster `reverse_index`, position ids and four-tap bilinear position-table interpolation, and render `<|image_start|>` + `<|patch|>` × (grid ÷ 4) + `<|image_end|>`. On the permanent wire ABI, this profile SHALL use the structural identifiers `WINDOWED_PATCH_IMAGE_PREPARATION`, `WindowedPatchImageSettings`, and `"windowed_patch"` carrying `max_image_tokens`, `image_mean`, `image_std`, and paired optional `start_token` and `end_token` strings (dropping `image_token` because `FrontendContract.image_tokens.feature_token` is mandatory, and keeping fixed `patch_size = 14` and `merge_size = 2` as processor constants). `layouts::bracketed::prepare_input` SHALL expand prompts in a single pass using `(feature_token, span.start_token, span.end_token)` from `FrontendContract.image_tokens` whenever `span.is_some()` (recording atomic spans in `PromptData.spans`), and SHALL fall back to `feature_token` plus processor `start_token`/`end_token` (or legacy `PatchMerge` strings) when `span.is_none()`, with bootstrap enforcing `span.is_some() ^ envelope_strings.is_some()` for `WindowedPatch`. Cached prepared-image validation in `conditioned.rs` SHALL verify `cu_window_seqlens` and `reverse_index` against the geometry without allocating temporary plan vectors, and `windowed_patch::windows` SHALL validate geometry fallibly (`Option<usize>`). `Windowed` vision packing SHALL pad `vision_cu_window_seqlens` to `graph_capacity / 64 + 2` for the selected `GraphKind::Vision` graph's `token_capacity` (and reject images with `patches > graph_capacity`), matching `tensor_layout(ImageLayoutKind::Windowed, "vision_cu_window_seqlens", graph.token_capacity)`. Core `ignition/preparation/frontend.py` SHALL validate only the `"windowed_patch"` wire payload shape via `IMAGE_PROFILES` and `_validate_image_payload`, while the recipe's `ImageProcessorSpec` SHALL validate Muse Glimmer checkpoint fields, read `max_image_tokens` from `image_processor`, and confirm that `<|patch|>`, `<|image_start|>`, and `<|image_end|>` encode as single tokens with `<|patch|>` matching `model["image_token_id"]`. The prepared vision graph SHALL run 37 window layers on the cell segments and 13 full layers on the image segments, un-permute, pixel-shuffle dim-major, apply the adapter, projection and RMSNorm, and inject the features at the `<|patch|>` positions.

#### Scenario: Vision parity
- **WHEN** the four card images and a ragged-grid image run through the prepared vision graph and through `MuseGlimmerModel.get_image_features`
- **THEN** the merged features agree feature-for-feature within BF16 tolerance and the token counts equal `smart_resize`'s

#### Scenario: Every image profile declares its width
- **WHEN** any `ImageSettings` variant, including `PatchMerge`, is materialized in Helios
- **THEN** its patch width and interpolation taps are the profile's own, and a MiniMax M3 image request no longer fails "image preprocessing differs from its prompt geometry"

#### Scenario: Non-maximal Vision graph packs Windowed metadata within graph capacity
- **WHEN** a multi-capacity `Windowed` core declares `patch_capacities = [1024, 4096, 16384]` and `Inputs::pack_vision` packs an image for a non-maximal Vision graph (`token_capacity = 1024` or `4096`) whose `vision_cu_window_seqlens` buffer has `token_capacity / 64 + 2` elements
- **THEN** `packing::prepare` pads `vision_cu_window_seqlens` to `token_capacity / 64 + 2` elements and `Inputs::pack_vision` succeeds without exceeding the bound graph buffer

#### Scenario: Muse Glimmer wire settings omit fixed patch and merge constants
- **WHEN** `WindowedPatchImageSettings` is validated in `ignition/preparation/frontend.py` and round-tripped through `helios/src/runtime_core/protobuf.rs`
- **THEN** the wire message omits fixed `patch_size`, `merge_size`, and redundant `image_token` (using `PATCH_SIZE = 14` and `MERGE_SIZE = 2` constants in `windowed_patch::Processor::load` and `FrontendContract.image_tokens.feature_token` for the placeholder token ID) and carries only `max_image_tokens`, `image_mean`, `image_std`, and paired optional `start_token` and `end_token`

#### Scenario: WindowedPatch wire settings use structural names and all-or-none optional envelope strings
- **WHEN** `WindowedPatchImageSettings` is validated in `ignition/preparation/frontend.py` and round-tripped through `helios/src/runtime_core/protobuf.rs`
- **THEN** both the three-field form (`max_image_tokens`, `image_mean`, `image_std`) and the five-field form (adding paired nonempty distinct `start_token`, `end_token`) round-trip under `"windowed_patch"` / `WINDOWED_PATCH_IMAGE_PREPARATION`, while a lone `start_token` or `end_token` or an unexpected `image_token` key is rejected

#### Scenario: Bracketed layout prefers FrontendContract image_tokens span over processor envelope strings
- **WHEN** `layouts::bracketed::prepare_input` runs on a core whose `FrontendContract.image_tokens` declares `span: Some(ImageSpan { start_token, end_token, .. })` and a `WindowedPatch` processor loaded without envelope strings
- **THEN** prompt expansion uses `(feature_token, start_token, end_token)` from `FrontendContract.image_tokens` and records each expanded span in `PromptData.spans`

#### Scenario: Extreme aspect ratio rejects when fallback grid exceeds max_image_tokens
- **WHEN** `windowed_patch::Processor::geometry` runs on an extreme aspect ratio (such as `1 × 1000` with `max_image_tokens = 1` or `4`) where all floor/ceil candidates are filtered out and the rounded fallback grid still exceeds `max_image_tokens`
- **THEN** `geometry` returns an `Error::Frontend(FrontendError::Input(_))` instead of admitting an over-budget grid

#### Scenario: Cached WindowedPatch images validate without heap allocation
- **WHEN** `conditioned.rs::valid_processed` checks a cached `ProcessedImages` record for a `WindowedPatch` processor
- **THEN** `matches_window_plan` validates `cu_window_seqlens` and `reverse_index` in place against `geometry`, accepting valid records and rejecting tampered window entries without allocating plan vectors

#### Scenario: Recipe ImageProcessorSpec checks tokenizer token-ID agreement
- **WHEN** the Muse Glimmer recipe prepares frontend metadata from a checkpoint snapshot whose tokenizer does not encode `<|patch|>` as a single token equal to `model["image_token_id"]` or does not encode `<|image_start|>` / `<|image_end|>` as single tokens
- **THEN** frontend preparation raises `ValueError` before emitting `ImageSettings`
