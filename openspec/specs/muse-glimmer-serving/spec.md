# muse-glimmer-serving Specification

## Purpose

Serves Muse Glimmer 30B NVFP4 on one GPU through its own `muse_glimmer_nvfp4` recipe: text with the Spark prompt grammar, images through a Glimmer image profile, and DFlash block drafting from the published assistant checkpoint.

## Requirements

### Requirement: The recipe pins its target and drafter
`ignition export muse-glimmer-1.5-30b-nvfp4 --gpus 0` SHALL prepare `meta-models/Muse-Glimmer-1.5-30B-NVFP4` at revision `10be8b0abc62ea899ac715f7d9ad29517b203604` (`MuseGlimmerForConditionalGeneration`) on one GPU through the standalone `muse_glimmer_1_5_nvfp4` recipe (identity contract `muse-glimmer-1.5-nvfp4.text.v1`, workload schema `muse_glimmer_1_5_nvfp4`), superseding and removing the retired Glimmer 1.0 `muse_glimmer_nvfp4` recipe, with the drafter `meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant` at revision `29586efd3008f8df8f0c6fd573ec283e3cd85e43` fetched into the hub cache unless `--no-mtp` is given or `--draft-model` names a local folder; more than one GPU is rejected; the declared `stored_bytes` equals the checkpoint index `total_size` (`17_401_429_896`) and the declared `draft_bytes` equals the drafter's `model.safetensors` size (`1_870_223_840`).

#### Scenario: Alias export
- **WHEN** the operator runs `ignition export muse-glimmer-1.5-30b-nvfp4 --gpus 0` with the pinned snapshot in the hub cache
- **THEN** preparation loads the mixed-precision text weights, the mixed-precision vision tower, and the W4A16 DFlash2 drafter, and writes a package whose served model name is `Muse-Glimmer-1.5-30B`

#### Scenario: Multi-GPU rejected
- **WHEN** the operator passes `--gpus 0,1`
- **THEN** export fails before loading weights with an error naming one GPU

#### Scenario: Old recipe name is gone
- **WHEN** `muse_glimmer` or `muse_glimmer_nvfp4` is given as a recipe name
- **THEN** the recipe registry carries only `muse_glimmer_1_5_nvfp4` for `MuseGlimmerForConditionalGeneration`, leaving `muse_glimmer` free for upstream and resolving local Glimmer 1.5 folders directly without architecture collision

#### Scenario: Assistant drafter rejected
- **WHEN** `--draft-model` names a folder whose `config.json` is the `MuseGlimmerAssistantModel` form (no `dflash_config`) or declares unsupported quantization or `online_mxfp8=True` on a W4A16 draft
- **THEN** preparation fails before loading draft weights with an explicit error naming the unsupported DFlash2 geometry or quantization

### Requirement: Text projections load from the checkpoint's ModelOpt NVFP4 metadata
Preparation SHALL read the checkpoint's ModelOpt `MIXED_PRECISION` `quantization_config.quantized_layers` mapping through `quantized_layers`, verify 156 `NVFP4` (W4A4, group 16) MLP projections (`mlp.{gate,up,down}_proj`), 260 `W4A16_NVFP4` (group 16, no `input_scale`) attention projections (`self_attn.{q,k,v,gate,o}_proj`), `W4A16_NVFP4` `embed_tokens` and `lm_head`, and 250 `MXFP8` (`weight_scale_inv`, group 32) plus 50 `W4A16_NVFP4` (`mlp.fc1`) vision tower projections, leaving norms, `patch_embedder`, `vision_adapter`, and `vision_projection` BF16; per-layer `q/k/v/gate` SHALL load as one 4-way fused `W4A16_NVFP4` group, `mlp.{gate,up}` as one fused `NVFP4` group, `lm_head` as a native packed `W4A16_NVFP4` weight shared with the drafter, `embed_tokens` chunk-dequantized row-wise to BF16 with `record_numeric_tensor`, and vision `attn.{q,k,v}` as one fused `MXFP8` group via `scale_name="weight_scale_inv"`; all recipe weight containers (`LayerWeights`, `ModelWeights`, `VisionWeights`) SHALL carry `@weight_container(...)` declarations and biased quantized projections SHALL record their bias tensors as numeric so export metadata validation passes.

#### Scenario: Fused groups honor calibration
- **WHEN** all 52 decoder layers load from the pinned checkpoint
- **THEN** `q/k/v/gate` share one `weight_scale_2` per layer into a single 4-way `W4A16_NVFP4` projection and `mlp.gate/up` share one `weight_scale_2`/`input_scale` pair into a single `NVFP4` projection with no `ValueError`

#### Scenario: Gemma 4 unchanged
- **WHEN** Gemma 4 NVFP4 configuration is parsed through `modelopt_nvfp4_layers`
- **THEN** the resulting layer map equals the map the private Gemma parser produced

#### Scenario: Gemma 4 weights-only configuration parses
- **WHEN** a ModelOpt NVFP4 `config_groups.group_0` declares 4-bit group-16 `weights` and no `input_activations`
- **THEN** the shared parser returns the layer map, as the private Gemma 4 parser did

#### Scenario: Glimmer refuses a checkpoint without W4A4 input activations
- **WHEN** a Muse Glimmer 1.5 config's MLP projections are not declared `NVFP4` group-16 (W4A4) or its attention/head/embedding projections are not `W4A16_NVFP4` group-16
- **THEN** the recipe's config loader raises `ValueError` naming the unsupported quantization before any weights load

#### Scenario: Mixed W4A4 and W4A16 preparation succeeds under native dense activations
- **WHEN** preparation runs with `--native-dense-activations` enabled
- **THEN** every `W4A16_NVFP4` projection lacking `activation_global_scale` (target attention, `lm_head`, prompt scoring, vision `mlp.fc1`, and all DFlash2 draft projections) stays on `activation_mode="a16"` while the 156 target MLP projections execute native W4A4 NVFP4 without raising `ValueError`

#### Scenario: Quantized vision operators release preparation scratch cleanly
- **WHEN** vision graphs prepare with MXFP8 and `W4A16_NVFP4` projections and `arena.release_preparation()` runs after tuning
- **THEN** every vision projection and varlen attention operator is functional, no bound operator retains the released arena tensor, and `operator_scratch_bytes` accurately reflects retained scratch

### Requirement: The decoder matches the canonical forward
The prepared decoder SHALL compute each layer as `input_layernorm → attention → post_attention_layernorm → residual add → pre_feedforward_layernorm → SwiGLU → post_feedforward_layernorm → residual add` with centered `(1 + w)` FP32-gain RMSNorms, attention with a single 4-way fused `[q|k|v|gate]` `W4A16_NVFP4` projection (`activation_mode="a16"`), scale-less q/k RMSNorm, FP32 query scaling `(q.float() * qk_scale_factor).to(bf16)`, RoPE `500000` on the 39 sliding layers and no positional encoding on the 13 global layers, the sigmoid gate applied to the raw attended value (no output norm), export-selectable 2048-token circular sliding rings (`bf16` default or `fp8`) staged via `PreparedWindowStaging` and committed via `commit_circular_kv`, export-selectable 128-token paged global histories (`fp8` default, `nvfp4` via `nvfp4_4o6k`, or `bf16`), `PreparedMLP` engaging SM120 PDL `PreparedFusedActDown` on W4A4 MLPs, the scale-less normed embedding, and logits `20·tanh(logits × output_multiplier / 20)` from the packed `W4A16_NVFP4` `lm_head`; Muse Spark's attention and contract modules SHALL stay unchanged as upstream ships them.

#### Scenario: Reference parity
- **WHEN** a traced prompt longer than 2048 tokens runs through the prepared prefill and decode graphs (default global `fp8` + local `bf16`, and optional global `nvfp4`) and through `hyperflare_recipes.reference.muse_glimmer`
- **THEN** the softcapped logits agree within `1e-1` relative L2 with top-1 agreement of at least `0.98` and the reference argmax inside the prepared decode top-3, and residual and final hidden states stay bounded across the 2048-token sliding window boundary

#### Scenario: Short prefill capacities slice staged sliding windows to capacity
- **WHEN** a short prefill graph (`prefill64`..`prefill2048`) constructs `AttentionScratch.rows(tokens)`
- **THEN** its staged sliding window buffers hold `ceil((2048 + tokens) / 128)` pages in `sliding_kv_cache_dtype` rather than leaking the full 4096-token staging extent or mismatching the ring dtype

#### Scenario: Spark unchanged
- **WHEN** the Muse Glimmer 1.5 recipe is present on the recipes branch
- **THEN** `hyperflare_recipes/recipes/muse_spark/attention.py` and `hyperflare_recipes/recipes/muse_spark/contract.py` remain untouched relative to `base/current`

### Requirement: The frontend renders the Glimmer template with recipient headers and ATEM tools
The package SHALL carry the Glimmer 1.5 checkpoint tokenizer and the annotated Glimmer 1.5 `chat_template.jinja` (source SHA-256 `ea996e9c9830d740c1527fbd51a3dd88ef2633bbfce9a6e969b2d617af5f5be3`), with `RECIPIENT_HEADERS` reasoning (`<|start|>assistant to=self<|message|> … <|eom|>`), `ATEM` tools, `<|eot|>`/`<|end_of_text|>` as end markers, `reasoning_effort` levels `low`, `medium`, `high`, and `xhigh` (default `xhigh`), `cutoff_date` and `current_date` (`strftime_now`) reachable through `chat_template_kwargs`, and `<|video|>` rejected. Helios's Jinja frontend SHALL additionally: (a) probe whether a template natively renders an OpenAI `response_format` JSON-schema mapping (`{"type": "json_schema", "json_schema": {"schema": ...}}`), forward that mapping for object schemas when supported (keeping `json_schema` templates first and falling back to system-prompt injection for boolean JSON schemas or unsupported templates), and keep `generation_prompt_is_prefix_invariant` conservative whenever `response_format` alters post-message tokens (such as on Kimi3/Kimi3.1 cores); (b) probe whether a Jinja template reacts to `enable_thinking`, lowering `reasoning_effort: "none"` to the template's lowest supported effort (`"low"` -> strength 8 on Glimmer 1.5) when `enable_thinking` is ignored, and resolving `"medium"` to `Effort::Medium` across Chat, nested `reasoning.effort`, Responses, and Messages on Jinja templates while preserving GLM, Qwen, DeepSeek, and TMLv0 contracts; and (c) preserve non-ordinary template control spans (such as `<|patch|>` inside a mixed text+image system message) across the Jinja `replace` filter while keeping request text and replacement text touching ordinary spans marked ordinary.

#### Scenario: Checkpoint parity
- **WHEN** the frontend parity test renders system/user/assistant turns, `low`/`medium`/`high`/`xhigh` reasoning efforts, tool calls with multiple and reordered results, `response_format` JSON schema, and continuation against the pinned Glimmer 1.5 tokenizer and template
- **THEN** prompt bytes, token IDs, and complete-message endpoints match the Transformers rendering

#### Scenario: Object versus boolean JSON schema lowering
- **WHEN** a request specifies `response_format` with an object JSON schema on Glimmer 1.5 versus a boolean JSON schema (`true`/`false`)
- **THEN** the object schema renders through Glimmer 1.5's native `response_format` template branch without duplicate system-prompt schema text, while the boolean schema falls back to Helios's system instruction rather than being dropped by the template's `is mapping` check

#### Scenario: Reasoning effort none and medium lowering across protocols
- **WHEN** a Glimmer 1.5 request sends `reasoning_effort: "none"` or sends `"medium"` via Chat, nested `reasoning.effort`, Responses, or Messages
- **THEN** `"none"` renders `Reasoning strength: 8.` (`"low"`) instead of escalating to `'xhigh'`, `"medium"` renders `Reasoning strength: 32.`, and existing GLM, Qwen, DeepSeek, and TMLv0 effort tests remain unchanged

#### Scenario: System message mixed text and image preserves control tokens across replace filter
- **WHEN** a Glimmer 1.5 request places both text and an image in `messages[0]` (`role: "system"` or `"developer"`)
- **THEN** the Jinja `replace` filter preserves `<|patch|>` as a non-ordinary template control token while keeping the surrounding system text ordinary

#### Scenario: Video rejected
- **WHEN** a request carries a video content part
- **THEN** the request fails with a validation error and no graph runs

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

### Requirement: DFlash drafting proposes up to fifteen tokens
With drafting enabled, each speculative round SHALL embed the pending token and fifteen mask tokens (`201818`, raw `embed_tokens` without the embedding norm), run the five-layer ModelOpt `W4A16_NVFP4` DFlash2 drafter (parsed through `modelopt_w4a16_nvfp4_layers`, with per-layer fused `qkv` and `gate_up`, a 5-part `GroupedLinearWeights` `context_kv` backed by caller-owned contiguous staging in `PreparedContext`, and BF16 convolutions, norms, and candidate selector) over 2048-position FP8 context rings populated via `compact_prefill=True` from target layers `1, 13, 25, 37, 49`, compute top-16 candidates on the shared `W4A16_NVFP4` bare `lm_head` (`output_multiplier=1.0`, `final_logit_softcapping=None`, `head_activation_mode="a16"`, `shortlist_only=True`), verify through the target with sliding-cache rollback and asynchronous mid-graph `grammar_delivery`, and commit accepted tokens into the rings; existing BF16 DFlash2 drafters SHALL load identically and `--no-mtp` SHALL skip draft download, weights, state, and graphs.

#### Scenario: Width-sixteen round
- **WHEN** a width-16 speculative round runs with the pinned `W4A16_NVFP4` drafter and all fifteen proposals pass verification (both unconstrained and under a JSON-schema grammar)
- **THEN** sixteen tokens are emitted, sixteen ring positions are written, and constrained requests execute at full speculative width via asynchronous `grammar_delivery`

#### Scenario: Text-only package
- **WHEN** the operator exports with `--no-mtp`
- **THEN** no drafter download occurs and the package carries no speculative graphs

#### Scenario: Drafter accepts on the pinned checkpoint
- **WHEN** the SM120 CUDA acceptance test runs a width-16 round on the pinned Glimmer 1.5 target and W4A16 DFlash2 drafter with a greedy prompt
- **THEN** the prepared proposals match the reference within quantization tolerance and at least one proposal is accepted

#### Scenario: Existing BF16 DFlash2 drafters unchanged
- **WHEN** `DraftWeights.load` loads a BF16 DFlash2 checkpoint without `quantization_config`
- **THEN** metadata validation and weight packing execute identically to before this change

### Requirement: Declared capacities and costs match the prepared layout
The recipe SHALL declare native context `1048576`, 128-token pages, concurrency `8` by default and `16` as the `--max-concurrency` ceiling, up to four images of 32 MiB, separable vision encoder (`--language-model-only`), model-card sampling defaults `temperature=1.0`, `top_p=0.95`, `top_k=64`, `max_draft_tokens=15`, packed speculative catalog `token_capacity=128` and `graph_budget=64`, export-time global KV precision `--kv-cache-dtype fp8|nvfp4|bf16` (default `fp8`) and local SWA-2048 precision `--sliding-kv-cache-dtype bf16|fp8` (default `bf16`), joint page-aligned `RankCosts` whose `state_row_bytes` and `page_bytes` equal `continuation_layout(...).row_bytes` and `page_bytes(...)` for every one of the 12 `(kv_cache_dtype, sliding_kv_cache_dtype, dflash)` combinations, dedicated Selene `checkpoint_encoding` mapping BF16 planes to `BFLOAT16`, NVFP4 planes to `BYTES`, and FP8 planes to `FP8_PAGE_512`, and tuning cache `identity` hashing both KV dtypes.

#### Scenario: Declaration test
- **WHEN** the declaration test loads the pinned configuration and evaluates `MuseGlimmer15Parameters.adjust_rank_costs` across all 12 combinations of `kv_cache_dtype in (fp8, nvfp4, bf16)`, `sliding_kv_cache_dtype in (bf16, fp8)`, and `dflash in (True, False)`
- **THEN** every combination's declared `(state_row_bytes, page_bytes)` equals `continuation_layout(...).row_bytes` and `page_bytes(...)` to the exact byte, `RECIPE.context` is `1048576`, `RECIPE.concurrency` is `8`, `RECIPE.max_concurrency` is `16`, `RECIPE.sampling_defaults` is `(1.0, 0.95, 64)`, and the alias resolves to `muse_glimmer_1_5_nvfp4`

#### Scenario: Selene codec layout classifies Glimmer 1.5 KV planes accurately
- **WHEN** `checkpoint_encoding` inspects real `muse_glimmer_1_5_nvfp4` continuation and page shapes under `fp8`, `nvfp4`, and `bf16` global KV and `bf16` or `fp8` sliding KV
- **THEN** BF16 global and sliding planes encode as `BFLOAT16` (never `FP8_PAGE_512`), NVFP4 global planes encode as `BYTES`, and FP8 global, sliding, and draft planes encode as `FP8_PAGE_512`

#### Scenario: Context ceiling
- **WHEN** `PreparationConfig(context=1048576 + 128)` is constructed
- **THEN** it is rejected with the error naming the `[128,1048576]` range, while `PreparationConfig(context=1048576)` is accepted

#### Scenario: Served window below the ceiling
- **WHEN** the operator runs the 1048576-token package with `--max-context-tokens 262144`
- **THEN** the served per-request context is 262144 and a request past it is refused with the context error, without re-export

#### Scenario: Default eight-request catalog
- **WHEN** `PreparationConfig(dflash=True, max_active=8, speculative_token_capacity=128)` is constructed
- **THEN** its round shapes hold width-one rounds at batches 1, 2, 4 and 8 and no batch above 8, the packed width-16 rounds `(8, 16, 9)` and `(8, 16, 128)`, no packed row count above 128, at most 64 packed rounds, and 128 sampled rows

#### Scenario: Sixteen-request ceiling catalog
- **WHEN** `PreparationConfig(dflash=True, max_active=16, speculative_token_capacity=128)` is constructed
- **THEN** its round shapes hold width-one rounds at batches 1, 2, 4, 8 and 16, the packed width-16 rounds `(16, 16, 17)`, `(16, 16, 128)` and `(8, 16, 128)`, no packed row count above 128, at most 64 packed rounds, and 256 sampled rows

#### Scenario: Admission at the default and the ceiling
- **WHEN** the operator exports with no `--max-concurrency` flag, or with `--max-concurrency 16`, and serves the package
- **THEN** the plan reports concurrency 8 or 16 respectively, a request beyond that count waits in the queue rather than being refused, `--max-concurrency 17` is refused with the error naming 1 through 16, and the export log's `Allocate cache` line reports the pages that bound each request to `pages ÷ concurrency × 128` guaranteed tokens while a lone request may still reach 1048576

### Requirement: The muse_glimmer recipe prepares the original-el8 QAD checkpoint
The upstream-derived `muse_glimmer` recipe SHALL prepare `original-el8/Muse-Glimmer-1.5-30B-NVFP4-MXFP8-QAD` on one GPU in both published layouts: BF16 embeddings with a BF16 output head, and NVFP4 embeddings with a per-tensor FP8 output head. It SHALL keep BF16 as the default KV cache type, and SHALL apply the checkpoint's calibrated FP8 KV scales only when an FP8 KV cache is selected. Preparation of `meta-models/Muse-Glimmer-1.5-30B-NVFP4` SHALL keep the same plan and precision.

#### Scenario: BF16 head layout is planned
- **WHEN** the operator exports a local folder holding the BF16 embedding and head layout
- **THEN** planning accepts it and the KV cache type is BF16 unless `--kv-cache-dtype fp8` is given

#### Scenario: FP8 head layout is planned
- **WHEN** the operator exports a local folder holding the NVFP4 embedding and per-tensor FP8 head layout on one GPU
- **THEN** planning accepts it and the target, the DFlash2 draft, speculative resume and prompt scoring use the checkpoint's FP8 head

#### Scenario: FP8 head on two GPUs is refused
- **WHEN** the same layout is prepared for two GPUs
- **THEN** preparation fails with an error naming the per-tensor FP8 `lm_head` and one GPU

#### Scenario: Unknown layout is refused
- **WHEN** the embeddings, the head or a projection declare a quantization outside the accepted layouts
- **THEN** the configuration is rejected before any weight is loaded, with an error naming the module

#### Scenario: Meta's checkpoint is unchanged
- **WHEN** Meta's checkpoint is planned with the same options
- **THEN** the planned weight bytes equal those of the recipe without this support, and no KV scale is read
