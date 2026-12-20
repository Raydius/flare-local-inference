# Upstream Muse Glimmer 1.5 runtime and component fixes as three clean PR branches

Tier: 2
Type: bug

## Stated Requirements

- "Is there anything that we patched while implementing Muse Glimmer 1.5 that warrants a PR?"
- "First ensure that these are not already solved upstream"
- "Let's do all of them."

## Root Cause

missing-edge-case: three standalone upstream defects uncovered while implementing Muse Glimmer 1.5 remain unsolved on live `NVIDIA/hyperflare-inference` `main` (`651d2b764`) and `local-inference-lab/hyperflare-recipes` `main` (`833a3a55e`): (1) `Frontend::json_template_support` (`helios/src/frontend/mod.rs:1247`) and `template_inputs` (`helios/src/server/request.rs:710`) probe only top-level `json_schema` and `response_format = "json_object"` and assume Jinja templates honor `enable_thinking: false`, so upstream templates such as `kimi3`/`kimi31` (`helios/tests/fixtures/templates/kimi31/chat_template.jinja:96,130`) fall back to generic `system_schema` injection and silently escalate `reasoning_effort: "none"` to `'max'`; (2) Jinja `replace` in `helios/src/frontend/jinja/vm.rs:939,1002` is omitted from span-preserving filters/methods, collapsing `Notes.ordinary` across mixed strings and neutralizing template-emitted control tokens; (3) `QuantizedProjection.__init__` omits `record_numeric_tensor(self.bias)` and `PreparedPromptScoring.__init__` hardcodes `activation_mode="auto"`, breaking `#1252` numeric tracking on biased quantized projections and crashing `--prompt-logprobs` with `--native-dense-activations` on uncalibrated `W4A16_NVFP4` heads.

## Blast Radius

1. `helios/src/frontend/mod.rs:1247` — `JsonTemplateSupport`, `Frontend::json_template_support`, `renders_response_format_json_schema`, `renders_enable_thinking`, and conservative `generation_prompt_is_prefix_invariant` when `response_format` alters post-message tokens (Core PR 1).
2. `helios/src/server/request.rs:710` — `template_inputs` object-only `Constraint::Json(schema)` lowering to `response_format` and `reasoning_effort: "none"` lowering on `enable_thinking`-agnostic Jinja templates (Core PR 1).
3. `helios/src/server/protocol/decode.rs:4095` — targeted Rust unit tests exercising `kimi31` and synthetic Jinja templates for object/boolean `response_format` schemas, `"none"` lowering, Kimi3 prefix invariance, and GLM/Qwen regressions (Core PR 1).
4. `docs/api.md:770` — API documentation for native `response_format` JSON-schema forwarding and Kimi K3/K3.1 thinking-off (`reasoning_effort: "none"`) lowering (`docs/api.md:809`) (Core PR 1).
5. `helios/src/frontend/jinja/vm.rs:939` — `filter`, `filter_value`, and `method` (`helios/src/frontend/jinja/vm.rs:1268`) span-preserving `"replace"` over `Notes.ordinary` byte spans (Core PR 2).
6. `helios/src/frontend/jinja/tests.rs:702` — unit tests verifying span-preserving `| replace(...)` and `.replace(...)` over mixed ordinary and template-control strings, including non-empty matches, ordinary `from`/`to`, `from=""`, `count=0`, and shifted `hints` (Core PR 2).
7. grepped `self.bias = bias` and `QuantizedProjection` across `~/dev/hyperflare-recipes/hyperflare_recipes/components/` — `hyperflare_recipes/components/linear.py` (line 644, `QuantizedProjection.__init__` `planes` missing `self.bias`) and `hyperflare_recipes/components/prompt_logprobs.py` (line 230, `PreparedPromptScoring.__init__` hardcoding `activation_mode="auto"` on uncalibrated `NVFP4LinearWeight` heads), plus `tests/components/test_weight_metadata.py` and `tests/components/test_prompt_projection_precision.py` (Recipes PR 1; omits `workspace` threading to avoid colliding with open upstream PR `#328`).
8. grepped `openspec/lessons.md` headings — consulted: `read-upstreams-contribution-rules-before-planning-a-pr`, `check-upstream-for-the-fix-before-writing-it`, and `upstream-moves-mid-replay-refreeze`.
9. grepped live `upstream/main` (`NVIDIA/hyperflare-inference@651d2b764`, `local-inference-lab/hyperflare-recipes@833a3a55e`) and open upstream PRs via `gh` — none of the three PR scopes have landed or are covered by an open PR (`hyperflare-recipes#571` covers Muse Glimmer 1.5 and `dflash2.py` staging; `#328` covers `prompt_logprobs.py` workspace sharing).
