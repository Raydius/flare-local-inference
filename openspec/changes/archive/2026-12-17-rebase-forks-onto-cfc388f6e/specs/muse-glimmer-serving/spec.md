## MODIFIED Requirements

### Requirement: Images follow the Glimmer image profile
The frontend SHALL resize each image to the integer patch grid (factor 28) under `max_image_tokens` (4096 for Muse Glimmer) closest to its aspect ratio—rejecting extreme aspect ratios whenever the fallback grid still exceeds `max_image_tokens`—resample with antialiased Lanczos (streaming vertical resampling preserving bounded working memory), normalize with mean and std 0.5 (rejecting any `image_mean` or `image_std` whose FP32 `× 255.0` or `0`/`255` normalized endpoints are non-finite or non-positive), emit patches `(temporal 2, channel, 14, 14)` in window order (32×32-patch cells, raster within a cell) with `cu_window_seqlens`, per-image `cu_seqlens`, a raster `reverse_index`, position ids and four-tap bilinear position-table interpolation, and render `<|image_start|>` + `<|patch|>` × (grid ÷ 4) + `<|image_end|>`. On the permanent wire ABI, this profile SHALL use the structural identifiers `WINDOWED_PATCH_IMAGE_PREPARATION = 13`, `ImageSettings.windowed_patch = 13`, `WINDOWED_IMAGE_LAYOUT = 12`, `WindowedPatchImageSettings`, and `"windowed_patch"` carrying `max_image_tokens`, `image_mean`, `image_std`, and an optional nested `ImageEnvelopeTokens envelope = 4` message (`start_token`, `end_token`), dropping `image_token` because `FrontendContract.image_tokens.feature_token` is mandatory and keeping fixed `patch_size = 14` and `merge_size = 2` as processor constants. `layouts::bracketed::prepare_input` SHALL expand prompts in a single pass using `(feature_token, span.start_token, span.end_token)` from `FrontendContract.image_tokens` whenever `span.is_some()` (recording atomic spans in `PromptData.spans` and positioning `ConditioningEvent` at `span_start`), and SHALL fall back to `feature_token` plus unified cached processor `Envelope` markers when `span.is_none()` (positioning `ConditioningEvent` at `feature_start`). Shared load validation in `validate_loaded_image_processor` (invoked by both `Bootstrap::load` and `Server::start`) SHALL enforce `span.is_some() ^ envelope.is_marker_only()` for `Windowed`, validate processor patch width via `fixed_patch_features` / `pixel_row_width` and pooling area `4`, and enforce `max_image_tokens + 2 <= prefill_chunk_size` and `<= span.max_tokens` for `Bracketed | Windowed` whenever `span.is_some()` (leaving `span: None` chunkable `Windowed` cores unbounded against `prefill_chunk_size`). Cached prepared-image validation in `conditioned.rs` SHALL verify `cu_window_seqlens` and `reverse_index` against the geometry without allocating temporary plan vectors, and `windowed_patch::windows` SHALL validate geometry fallibly (`Option<usize>`). `Windowed` vision packing SHALL pad `vision_cu_window_seqlens` to `graph_capacity / 64 + 2` for the selected `GraphKind::Vision` graph's `token_capacity` (and reject images with `patches > graph_capacity`), matching `tensor_layout(ImageLayoutKind::Windowed, &vision, "vision_cu_window_seqlens", graph.token_capacity)`. Core `ignition/preparation/frontend.py` SHALL validate only the `"windowed_patch"` wire payload shape (including exact IEEE-754 FP32 normalization-endpoint finiteness and nested `envelope` strings) via `IMAGE_PROFILES` and `_validate_image_payload`, while the recipe's `ImageProcessorSpec` SHALL validate Muse Glimmer checkpoint fields, read `max_image_tokens` from `image_processor`, and confirm that `<|patch|>`, `<|image_start|>`, and `<|image_end|>` encode as single tokens with `<|patch|>` matching `model["image_token_id"]`. The prepared vision graph SHALL run 37 window layers on the cell segments and 13 full layers on the image segments, un-permute, pixel-shuffle dim-major, apply the adapter, projection and RMSNorm, and inject the features at the `<|patch|>` positions.

#### Scenario: Vision parity
- **WHEN** the four card images and a ragged-grid image run through the prepared vision graph and through `MuseGlimmerModel.get_image_features`
- **THEN** the merged features agree feature-for-feature within BF16 tolerance and the token counts equal `smart_resize`'s

#### Scenario: Every image profile declares its width
- **WHEN** any `ImageSettings` variant, including `PatchMerge`, `AreaBudget`, `MaxSidePatchMerge`, and `WindowedPatch`, is materialized in Helios
- **THEN** its patch width and interpolation taps are resolved through `patch_features()` / `fixed_patch_features()` / `pixel_row_width()`, and a MiniMax M3 image request does not fail "image preprocessing differs from its prompt geometry"

#### Scenario: Non-maximal Vision graph packs Windowed metadata within graph capacity
- **WHEN** a multi-capacity `Windowed` core declares `patch_capacities = [1024, 4096, 16384]` and `Inputs::pack_vision` packs an image for a non-maximal Vision graph (`token_capacity = 1024` or `4096`) whose `vision_cu_window_seqlens` buffer has `token_capacity / 64 + 2` elements
- **THEN** `packing::prepare` pads `vision_cu_window_seqlens` to `token_capacity / 64 + 2` elements and `Inputs::pack_vision` succeeds without exceeding the bound graph buffer

#### Scenario: Muse Glimmer wire settings omit fixed patch and merge constants
- **WHEN** `WindowedPatchImageSettings` is validated in `ignition/preparation/frontend.py`, serialized through `heliopause` (`prost_reflect`), and round-tripped through `helios/src/runtime_core/protobuf.rs`
- **THEN** the wire message omits fixed `patch_size`, `merge_size`, and redundant `image_token` (using `PATCH_SIZE = 14` and `MERGE_SIZE = 2` constants in `windowed_patch::Processor::load` and `FrontendContract.image_tokens.feature_token` for the placeholder token ID) and carries only `max_image_tokens`, `image_mean`, `image_std`, and optional nested `ImageEnvelopeTokens envelope = 4`

#### Scenario: WindowedPatch wire settings use structural names and all-or-none optional envelope strings
- **WHEN** `WindowedPatchImageSettings` is validated in `ignition/preparation/frontend.py`, serialized through `heliopause` (`prost_reflect`), and round-tripped through `helios/src/runtime_core/protobuf.rs`
- **THEN** both the envelope-omitted form (`{max_image_tokens, image_mean, image_std}`) and the nested-envelope form (`{..., envelope: {start_token, end_token}}`) round-trip under tag `13` (`WINDOWED_PATCH_IMAGE_PREPARATION = 13`, `ImageSettings.windowed_patch = 13`, `"windowed_patch"`) and `WINDOWED_IMAGE_LAYOUT = 12`, while partial/empty/duplicate envelope tokens or an unexpected `image_token` key are rejected

#### Scenario: WindowedPatch rejects FP32 normalization overflow in Rust and Python
- **WHEN** `windowed_patch::Processor::load` or `_validate_image_payload("windowed_patch", ...)` receives `image_mean` or `image_std` values whose `× 255.0` product or `0`/`255` normalized endpoints overflow FP32 (such as `image_mean = [1e38, 0.5, 0.5]` or `image_std = [1e-45, 0.5, 0.5]`)
- **THEN** validation rejects the settings with an error before any lookup table or wire payload is produced

#### Scenario: Bracketed and Windowed load validation enforces atomic-span bounds when span is present
- **WHEN** `validate_loaded_image_processor` loads a `Windowed` core declaring `image_tokens.span: Some(ImageSpan { max_tokens, .. })` with `max_image_tokens + 2 > span.max_tokens` or `max_image_tokens + 2 > prefill_chunk_size`
- **THEN** load fails with an explicit envelope-bound error at both `Bootstrap::load` and `Server::start`, while a `span: None` chunkable `Windowed` core with nested `envelope` markers remains accepted even when `max_image_tokens + 2 > prefill_chunk_size`

#### Scenario: Bracketed layout prefers FrontendContract image_tokens span over processor envelope strings
- **WHEN** `layouts::bracketed::prepare_input` runs on a core whose `FrontendContract.image_tokens` declares `span: Some(ImageSpan { start_token, end_token, .. })` and a `WindowedPatch` processor loaded without `envelope`
- **THEN** prompt expansion uses `(feature_token, start_token, end_token)` from `FrontendContract.image_tokens`, positions `ConditioningEvent` at `span_start`, and records each expanded span in `PromptData.spans`

#### Scenario: Extreme aspect ratio rejects when fallback grid exceeds max_image_tokens
- **WHEN** `windowed_patch::Processor::geometry` runs on an extreme aspect ratio (such as `1 × 1000` with `max_image_tokens = 1` or `4`) where all floor/ceil candidates are filtered out and the rounded fallback grid still exceeds `max_image_tokens`
- **THEN** `geometry` returns an `Error::Frontend(FrontendError::Input(_))` instead of admitting an over-budget grid

#### Scenario: Cached WindowedPatch images validate without heap allocation
- **WHEN** `conditioned.rs::valid_processed` checks a cached `ProcessedImages` record for a `WindowedPatch` processor
- **THEN** `matches_window_plan` validates `cu_window_seqlens` and `reverse_index` in place against `geometry`, accepting valid records and rejecting tampered window entries without allocating plan vectors

#### Scenario: Recipe ImageProcessorSpec checks tokenizer token-ID agreement
- **WHEN** the Muse Glimmer recipe prepares frontend metadata from a checkpoint snapshot whose tokenizer does not encode `<|patch|>` as a single token equal to `model["image_token_id"]` or does not encode `<|image_start|>` / `<|image_end|>` as single tokens
- **THEN** frontend preparation raises `ValueError` before emitting `ImageSettings`
