# Delta for muse-glimmer-serving

## MODIFIED Requirements

### Requirement: Images follow the Glimmer image profile

The frontend SHALL resize each image to the integer patch grid (factor 28) under `max_image_tokens` (4096 for Muse Glimmer) closest to its aspect ratio, resample with antialiased Lanczos, normalize with mean and std 0.5, emit patches `(temporal 2, channel, 14, 14)` in window order (32×32-patch cells, raster within a cell) with `cu_window_seqlens`, per-image `cu_seqlens`, a raster `reverse_index`, position ids and four-tap bilinear position-table interpolation, and render `<|image_start|>` + `<|patch|>` × (grid ÷ 4) + `<|image_end|>`. `MuseGlimmerImageSettings` SHALL carry only variable profile settings (`max_image_tokens`, `image_mean`, `image_std`, `image_token`, `start_token`, `end_token`), keeping fixed `patch_size = 14` and `merge_size = 2` as processor constants. `Windowed` vision packing SHALL pad `vision_cu_window_seqlens` to `graph_capacity / 64 + 2` for the selected `GraphKind::Vision` graph's `token_capacity` (and reject images with `patches > graph_capacity`), matching `tensor_layout(ImageLayoutKind::Windowed, "vision_cu_window_seqlens", graph.token_capacity)`. Core `ignition/preparation/frontend.py` SHALL validate only the `"muse_glimmer"` wire payload shape via `IMAGE_PROFILES` and `_validate_image_payload`, while the recipe's `ImageProcessorSpec` SHALL validate Muse Glimmer checkpoint fields, read `max_image_tokens` from `image_processor`, and confirm that `<|patch|>`, `<|image_start|>`, and `<|image_end|>` encode as single tokens with `<|patch|>` matching `model["image_token_id"]`. The prepared vision graph SHALL run 37 window layers on the cell segments and 13 full layers on the image segments, un-permute, pixel-shuffle dim-major, apply the adapter, projection and RMSNorm, and inject the features at the `<|patch|>` positions.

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
- **WHEN** `MuseGlimmerImageSettings` is validated in `ignition/preparation/frontend.py` and round-tripped through `helios/src/runtime_core/protobuf.rs`
- **THEN** the wire message contains only `max_image_tokens`, `image_mean`, `image_std`, `image_token`, `start_token`, and `end_token`, and `muse_glimmer::Processor::load` uses fixed `PATCH = 14` and `MERGE = 2`

#### Scenario: Recipe ImageProcessorSpec checks tokenizer token-ID agreement
- **WHEN** the Muse Glimmer recipe prepares frontend metadata from a checkpoint snapshot whose tokenizer does not encode `<|patch|>` as a single token equal to `model["image_token_id"]` or does not encode `<|image_start|>` / `<|image_end|>` as single tokens
- **THEN** frontend preparation raises `ValueError` before emitting `ImageSettings`
