# Add standalone Muse Glimmer 1.5 30B NVFP4 DFlash2 recipe superseding Glimmer 1.0

Tier: 3
Type: feature

## Stated Requirements

- "I need to create a recipe to ignite Muse Glimmer 1.5 30B NVFP4 with Dflash2.  I’ve already downloaded the checkpoint and the draft.  Review Meta’s reference engine and the current advancements in Flare to arrive at the optimal build recipe. https://github.com/meta-models/muse-inference"
- "1. New standalone that supercedes the old muse_glimmer_nvfp4"
- "2. - global 13: Use FP8 to begin with, this should be optional on export - local 39: I am open to recommendations here, it should be optional on export"
- "3. the target is rtx pro 6000 for now"
- "4. include any fixes or optimizations"
- "Include the extras" (adding: Helios `reasoning_effort` `"none"`/`"medium"` lowering for templates without `enable_thinking` and nested/Responses `"medium"` on Jinja templates; span-preserving Jinja `| replace(...)` control-token handling for mixed text+image system messages)

## Why

Meta released Muse Glimmer 1.5 30B NVFP4 (`meta-models/Muse-Glimmer-1.5-30B-NVFP4`) with a paired W4A16 NVFP4 DFlash2 drafter (`meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant`), replacing Glimmer 1.0's uniform W4A4 NVFP4 text weights and BF16 drafter with ModelOpt `MIXED_PRECISION` QAD weights (W4A4 MLP, W4A16 attention/`embed_tokens`/`lm_head`, mixed MXFP8 + W4A16 vision tower), a bare-`lm_head` DFlash2 drafter, and an updated `xhigh` ATEM chat template. The existing `muse_glimmer_nvfp4` recipe cannot load Glimmer 1.5's mixed-precision checkpoint or W4A16 drafter and predates Flare `v0.7.7-r2` advancements (SM120 PDL `PreparedFusedActDown`, `nvfp4_4o6k` global paged KV, `PreparedWindowStaging`, `shortlist_only`, `compact_prefill`, and asynchronous mid-graph `grammar_delivery`).

## What Changes

- **Core fork (`flare-local-inference`)**:
  - Extend Helios Jinja template probing and request lowering (`helios/src/frontend/mod.rs`, `helios/src/server/request.rs`, `helios/src/server/protocol/decode.rs`) so: (a) templates reading the OpenAI `response_format` JSON-schema mapping (`response_format.get('type') == 'json_schema'`, as Glimmer 1.5's `chat_template.jinja` does) receive the `response_format` mapping directly for object schemas instead of falling back to system-prompt schema injection; (b) Jinja templates that ignore `enable_thinking` (such as Glimmer 1.5) lower `reasoning_effort: "none"` to their lowest supported effort (`"low"` -> strength 8) instead of escalating to default `'xhigh'`, and resolve `"medium"` to `"medium"` (strength 32) across Chat, nested `reasoning.effort`, Responses, and Messages while preserving TMLv0/GLM/Qwen/DeepSeek behavior.
  - Update `helios/src/frontend/jinja/vm.rs` so the `replace` filter preserves non-ordinary template control spans (such as `<|patch|>` emitted by `render_content` inside Glimmer 1.5's system message before `| replace(...)`) while keeping request-derived text and replacement text touching ordinary spans marked ordinary.
- **Recipes fork (`hyperflare-recipes`)**:
  - **BREAKING**: Add standalone recipe `muse_glimmer_1_5_nvfp4` (alias `muse-glimmer-1.5-30b-nvfp4`, served model name `Muse-Glimmer-1.5-30B`) pinning `meta-models/Muse-Glimmer-1.5-30B-NVFP4` (`10be8b0abc62ea899ac715f7d9ad29517b203604`) and `meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant` (`29586efd3008f8df8f0c6fd573ec283e3cd85e43`), and retire/remove the superseded Glimmer 1.0 `muse_glimmer_nvfp4` recipe and its package/registry/test entries.
  - Extend `hyperflare_recipes/components/dflash2_weights.py` to load ModelOpt `W4A16_NVFP4` DFlash2 checkpoints (shared per-layer `weight_scale_2` across `q/k/v` and `gate/up`, and 5-part `GroupedLinearWeights` for `context_kv`) alongside existing BF16 DFlash2 checkpoints.
  - Add `SlidingKvCacheDtypeParameters` (`--sliding-kv-cache-dtype bf16|fp8`, default `bf16`) in `hyperflare_recipes/parameters.py` alongside `KvCacheDtypeParameters` (`--kv-cache-dtype fp8|nvfp4|bf16`, default `fp8`) for export-time global and local KV cache precision selection.
  - Build `muse_glimmer_1_5_nvfp4` with single fused `[q|k|v|gate]` `W4A16_NVFP4` attention (`activation_mode="a16"`), FP32 `qk_scale_factor`, `PreparedWindowStaging` + `commit_circular_kv` over configurable BF16/FP8 SWA-2048 rings, configurable FP8/`nvfp4_4o6k`/BF16 global paged KV, `PreparedMLP` SM120 PDL `PreparedFusedActDown` on W4A4 MLPs, native `W4A16_NVFP4` `lm_head` shared with the drafter, chunked `W4A16_NVFP4 -> BF16` `embed_tokens`, mixed MXFP8 + `W4A16_NVFP4` separable ViT-G/14 vision encoder, bare-`lm_head` DFlash2 with `shortlist_only=True` and `compact_prefill=True`, asynchronous mid-graph `grammar_delivery`, model-card `SamplingDefaults(1.0, 0.95, 64)`, and Glimmer 1.5's annotated `chat_template.patch.json`.
  - Update `README.md`, `docs/model-preparation.md`, `docs/models/gemma4-and-muse.md`, `docs/TODO.txt`, `pyproject.toml`, and CPU + SM120 GPU test suites for the new recipe and retired 1.0 recipe.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `muse-glimmer-serving` — replaces Glimmer 1.0 (`muse_glimmer_nvfp4`) requirements with Glimmer 1.5 (`muse_glimmer_1_5_nvfp4`): pinned `meta-models/Muse-Glimmer-1.5-30B-NVFP4` and `-assistant`, `MIXED_PRECISION` target/vision/draft weight loading, fused `[q|k|v|gate]` attention, export-selectable global (`fp8|nvfp4|bf16`, default `fp8`) and local SWA-2048 (`bf16|fp8`, default `bf16`) KV cache dtypes, bare-`lm_head` W4A16 DFlash2 with `shortlist_only`, `compact_prefill`, and async `grammar_delivery`, model-card sampling defaults `(1.0, 0.95, 64)`, and Glimmer 1.5's `xhigh` ATEM template with native `response_format` JSON-schema rendering.

## Impact

- **Core repo (`flare-local-inference`)**: `helios/src/frontend/mod.rs`, `helios/src/frontend/jinja/vm.rs`, `helios/src/server/request.rs`, `helios/src/server/protocol/decode.rs`, `ignition/preparation/quantization.py`, core docs, and frontend/request/protocol unit tests; no Protobuf wire format or existing-core compatibility changes (previously exported Glimmer 1.0 cores keep loading cleanly under Principle 6).
- **Recipes repo (`hyperflare-recipes`)**: `hyperflare_recipes/components/dflash2_weights.py`, `hyperflare_recipes/parameters.py`, new `hyperflare_recipes/recipes/muse_glimmer_1_5_nvfp4/`, removal of `hyperflare_recipes/recipes/muse_glimmer_nvfp4/`, `hyperflare_recipes/recipes/__init__.py`, `hyperflare_recipes/reference/muse_glimmer.py`, `pyproject.toml`, docs, and tests.
- **Target hardware**: single-GPU 96 GB RTX PRO 6000 (SM120) with default `max_concurrency=8`, ceiling `16`, `prefill_chunk=4096`, `draft_tokens=15`, `token_capacity=128`, `graph_budget=64`, and native `1,048,576` context.

## Blast Radius

1. `helios/src/frontend/mod.rs:1247` — `Frontend::json_template_support` currently probes only `json_schema` (bare schema) and `response_format = "json_object"`; adding a `response_format` JSON-schema mapping probe plus an `enable_thinking` sensitivity probe (`renders_enable_thinking`) unlocks Glimmer 1.5's native template branch and prevents `"none"` escalation without altering templates that consume `json_schema` or `enable_thinking`.
2. `helios/src/server/request.rs:710` and `helios/src/server/protocol/decode.rs:650` — `Constraint::Json(schema)` lowering must forward `{"type": "json_schema", "json_schema": {"schema": schema}}` for object schemas when supported, and `reasoning_effort` lowering must map `"none"` to the lowest supported effort on `enable_thinking`-agnostic Jinja templates and resolve `"medium"` cleanly across Chat, nested `reasoning.effort`, Responses, and Messages without changing TMLv0/GLM/Qwen/DeepSeek contracts.
3. `helios/src/frontend/jinja/vm.rs:924` and `helios/src/frontend/jinja/vm.rs:999` — `filter`'s `exact` set excludes `"replace"`, causing `ordinary_result` to mark template-emitted `<|patch|>` ordinary when Glimmer 1.5's system message chains `| replace(...)` over mixed text+image content; span-preserving replacement keeps template control tokens special while preserving ordinary-text isolation on request text.
4. `ignition/preparation/quantization.py:47` — `quantized_layers` and `linear_format` (`:59`) already parse `modelopt` `MIXED_PRECISION` (`NVFP4`, `W4A16_NVFP4`, `MXFP8`); adding `modelopt_w4a16_nvfp4_layers` supports ModelOpt single-algorithm `W4A16_NVFP4` + `exclude_modules` drafter configs.
5. `docs/cli-design.md:196` and `docs/TODO.md:57` — core repository docs referencing retired `muse_glimmer_nvfp4`.
6. grepped `muse_glimmer_nvfp4|muse-glimmer` across `~/dev/hyperflare-recipes` — 18 affected paths in the recipes repo to supersede/update: `hyperflare_recipes/recipes/__init__.py` (lines 48, 53), `hyperflare_recipes/recipes/muse_glimmer_nvfp4/*`, `hyperflare_recipes/reference/muse_glimmer.py`, `pyproject.toml` (line 82), `README.md` (line 33), `docs/model-preparation.md` (lines 206, 232), `docs/models/gemma4-and-muse.md` (line 65), `docs/TODO.txt` (lines 728, 772, 782), `tests/cli/test_draft_checkpoints.py` (lines 19, 77, 84, 279, 299-305), `tests/cli/test_models.py` (line 26), `tests/cli/test_planning.py` (line 532), `tests/frontend/test_muse_glimmer.py` (line 23), `tests/preparation/test_frontend_metadata.py` (lines 38, 388-401), `tests/recipes/test_fleet_codec_layout.py` (line 26), `tests/recipes/test_vision_scratch.py` (line 32), and `tests/recipes/muse_glimmer_nvfp4/*`.
7. grepped `def load` and `validate_metadata` across `~/dev/hyperflare-recipes` `hyperflare_recipes/components/dflash2_weights.py` — lines 49-122 currently reject non-BF16 draft tensors and assume a single fused `context_kv` tensor; extending to `W4A16_NVFP4` affects every DFlash2 recipe (`qwen38`, `qwen38_dense`, `muse_spark`, `inkling2`, `nemotron_h`) so existing BF16 loading behavior must remain byte-identical.
8. grepped `class KvCacheDtypeParameters` across `~/dev/hyperflare-recipes` `hyperflare_recipes/parameters.py` — line 1092 defines `--kv-cache-dtype` (`fp8`, `nvfp4`, `bf16`); adding `SlidingKvCacheDtypeParameters` (`--sliding-kv-cache-dtype bf16|fp8`) shares the `ParameterGroup` lifecycle (`validate`, `adjust_rank_costs`, manifest serialization) without altering existing recipes.
9. grepped `openspec/lessons.md` headings — consulted: `a-replacement-core-keeps-the-replaced-profiles-capabilities` (preserve vision, 4 images, 1M context, c=8/16, packed W=16), `a-declared-cost-may-be-a-reservation-not-an-allocation` (exact `RankCosts` vs prepared `continuation_layout`/`page_bytes` across all KV dtype combinations), and `serve-from-the-operators-running-profile`.
