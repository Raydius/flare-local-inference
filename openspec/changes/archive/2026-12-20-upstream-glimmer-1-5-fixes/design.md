# Design — upstream-glimmer-1-5-fixes

## Approach

Prepare three independent, minimal upstream PR branches cut directly on the live upstream `main` tips (`NVIDIA/hyperflare-inference@651d2b764` and `local-inference-lab/hyperflare-recipes@833a3a55e`), each in its own isolated git worktree carrying only that PR's own hunks, validated against a pristine base checkout of the same upstream tip, reviewed against the target repo's staged `docs/design-review.md` and `.agents/skills/repo-prose/SKILL.md`, and paired with a four-part upstream PR description ending in `Discord: djRadRacer`.

### Core PR 1: `pr/helios-jinja-response-format-and-none-effort` (`NVIDIA/hyperflare-inference`)

- **`helios/src/frontend/mod.rs`**:
  - Extend `JsonTemplateSupport` with `response_format_json_schema: bool`, `response_format_alters_suffix: bool`, and `json_schema_alters_suffix: bool`, reusing the clock-bracketed `add_generation_prompt=false` baseline and schema/object renders so `add_generation_prompt=true` is only probed when `add_generation_prompt=false` did not already mutate post-message text.
  - Expose `pub fn renders_response_format_json_schema(&self) -> bool` and keep `generation_prompt_is_prefix_invariant` conservative when either `response_format` or `json_schema` is set and its probe altered post-message suffix text (protecting upstream `kimi3`/`kimi31` and any `json_schema`-suffix templates even though both keys remain in `NON_FORMATTING_TEMPLATE_KEYS`).
  - Extend `effort_levels` probing in `Frontend::resolve_effort` to probe `["none", "minimal", "low", "medium", "high", "xhigh", "max"]`, recording both the accepted levels and whether the template renders any distinct effort output (`has_distinct`, exposed as `renders_reasoning_effort()`), and filtering `"none"`, `"minimal"`, and `"medium"` whenever `has_distinct` holds and their output matches the unknown-effort `fallback`.
  - Add a lazy clock-bracketed `enable_thinking_sensitive: OnceLock<bool>` probe (`pub fn renders_enable_thinking(&self) -> bool`).
- **`helios/src/server/request.rs`**:
  - In `Constraint::Json(schema)` lowering, check `frontend.renders_json_schema()` first, then `schema.is_object() && frontend.renders_response_format_json_schema()` to insert `response_format = {"type": "json_schema", "json_schema": {"schema": schema}}`, else fall back to `system_schema` (preserving boolean JSON schema handling).
  - When `frontend.prompt_encoder() == PromptEncoder::Jinja`, `options.get("enable_thinking") == Some(&Value::Bool(false))`, no explicit `opts.effort` was set, `!frontend.renders_enable_thinking()`, and `frontend.renders_reasoning_effort()`, resolve `reasoning_effort` via `frontend.resolve_effort(&["none", "minimal", "low"])` so `kimi3`/`kimi31` lower thinking-off to `"low"` instead of escalating to `'max'`, while templates ignoring both `enable_thinking` and `reasoning_effort` stay on the fast prefix-invariance path.
  - Explicitly exclude fork-only `Effort::ResponsesMedium` so Responses `"medium"` behavior is completely unchanged.
- **`docs/api.md` & `helios/src/server/protocol/decode.rs`**:
  - Update `docs/api.md:770,809-810` to document native `response_format` JSON-schema mapping forwarding (for object schemas) and `reasoning_effort: "none"` lowering to the lowest supported effort on `enable_thinking`-agnostic Jinja templates (including Kimi K3/K3.1 -> `low`).
  - Add targeted Rust unit tests covering `kimi31`-shaped and synthetic Jinja templates: object vs boolean `response_format` JSON-schema lowering, `"none"` lowering on `enable_thinking`-agnostic templates (including `"none"`/`"minimal"`/`"low"` preference and effort-agnostic no-op preservation), `kimi3`/`kimi31` conservative prefix invariance under `response_format` and `json_schema`, and GLM/Qwen/DeepSeek/TMLv0 carried regressions.

### Core PR 2: `pr/helios-jinja-replace-ordinary-spans` (`NVIDIA/hyperflare-inference`)

- **`helios/src/frontend/jinja/vm.rs`**:
  - Make Jinja `replace` span-preserving over `Value::String` `Notes.ordinary` byte ranges in `filter`/`filter_value` when `v.as_str().is_some()` and `!args.first().is_some_and(Value::has_ordinary)` (ordinary `from` stays conservatively ordinary).
  - Have `method` delegate `"replace"` directly to `filter` without duplicating the `exact`/`ordinary_result` wrapping (mark `"replace"` as handled inside `method` only when delegating to `filter`, which already applies `exact`/`ordinary_result`).
  - Implement replacement using direct `&text[cursor..at]` slicing and a single advancing cursor over borrowed sorted `v.ordinary()` ranges (avoiding per-match `v.piece(...).append(...)` heap allocations and $O(M \cdot R)$ linear scans), preserving untouched non-ordinary spans, marking replaced spans that overlap ordinary text ordinary (and appending `to_val` with its own spans otherwise), and shifting `notes.hints` accurately (clearing hints when `from.is_empty()`).
- **`helios/src/frontend/jinja/tests.rs`**:
  - Add dedicated unit tests exercising non-empty matches over mixed ordinary + non-ordinary control tokens (both `| replace(...)` and `.replace(...)`), ordinary `from` (conservative ordinary fallback), ordinary `to`, `from == ""`, `count == 0`, bounded `count`, and shifted `hints` preservation.

### Recipes PR 1: `pr/components-bias-metadata-and-w4a16-prompt-logprobs` (`local-inference-lab/hyperflare-recipes`)

- **`hyperflare_recipes/components/linear.py`**:
  - Include `self.bias` in `planes` (`planes = (*self.parts, self.activation_scale, self.bias)`) inside `QuantizedProjection.__init__` after `validate_bias` and `blockscaled.plan` succeed, so every non-None bias tensor is recorded via `record_numeric_tensor` while rejected `QuantizedProjection` calls cannot mutate `NumericStorage`.
- **`hyperflare_recipes/components/prompt_logprobs.py`**:
  - In `PreparedPromptScoring.__init__`, select `activation_mode = "a16"` when `isinstance(weight, NVFP4LinearWeight) and weight.activation_global_scale is None`, keeping `"auto"` for all other quantized weights (matching `hyperflare_recipes/components/tether.py` lines 32–35). Omit `workspace` forwarding so the PR does not collide with open upstream PR `#328`.
- **Tests**:
  - Extend `tests/components/test_weight_metadata.py` (`test_linear_weight_storage_is_numeric`) to verify `QuantizedProjection` bias numeric metadata under real `NumericStorage` (plus a focused CPU test in `tests/components/test_quantized_projection_bias.py` verifying both acceptance and non-mutation on rejected bias validation, dropping the fork-only `load_linear(..., scale_name=...)` test).
  - Extend `tests/components/test_prompt_projection_precision.py` to test `PreparedPromptScoring` selecting `"a16"` for uncalibrated `NVFP4LinearWeight` and keeping `"auto"` for calibrated `NVFP4LinearWeight` (and verify `QuantizedProjection` still raises `ValueError` under `native_dense_activations=True` when given `"auto"` directly).

### Validation & Upstream Hygiene

- Fetch live `upstream/main` in both repositories immediately before cutting worktrees (recording the exact commit hashes; if `upstream/main` has advanced past `651d2b764` / `833a3a55e`, verify the fixes have not landed in the delta and cut on the latest tip).
- Create pristine base worktrees alongside each PR worktree (or one pristine base per repo) and run identical targeted Rust (`cargo test --locked --release --manifest-path helios/Cargo.toml --features server --lib` + doc/hook tests) and Python (`pytest`) suites on both branch and base, verifying zero branch-only failures and confirming every new test is absent or failing on the base.
- Enable `.githooks/commit-msg` in each worktree, review staged diffs against staged `docs/design-review.md` (`a8c2` core, `8e6b` recipes) and `.agents/skills/repo-prose/SKILL.md`, sign commits with `Signed-off-by: Ray Dollete <ray@raydollete.com>` and `Design-Signed-Off-By`, and push PR branches / open PRs with four-part bodies ending in `Discord: djRadRacer` (disclosing skipped GPU/full-suite checks explicitly).

### Visual claims

- none — this change cuts upstream runtime and recipe PR branches with no UI or rendered visual output.

### Conventions consulted

- `openspec/specs/upstream-contribution-branch/spec.md` — PR branches cut on live `upstream/main` carrying only patch hunks, validated against pristine base, signed with staged `docs/design-review.md` digest, with evidence disclosed by source.
- Live `NVIDIA/hyperflare-inference@651d2b764:AGENTS.md` and `docs/design-review.md` (`a8c2`) — four-part commit/PR explanation order, `Discord: djRadRacer` contact line, `repo-prose` skill, and `.githooks/commit-msg` activation.
- Live `local-inference-lab/hyperflare-recipes@833a3a55e:AGENTS.md` and `docs/design-review.md` (`8e6b`) — same four-part structure, `Discord:` line, and `tether.py` W4A16 `"a16"` convention.

### Explicit Rejections

- Bundling `Effort::ResponsesMedium` into Core PR 1 — rejected because no upstream Jinja template declares `"medium"` and it alters carried Responses `"medium"` behavior without an upstream caller.
- Forwarding `workspace=None` in `PreparedPromptScoring` — rejected because open upstream PR `hyperflare-recipes#328` already touches `prompt_logprobs.py` for shared scratch/workspace threading.
- Upstreaming `modelopt_w4a16_nvfp4_layers`, W4A16 DFlash2 loading, `DirectWeightLoader.load_linear(..., scale_name=...)`, `SlidingKvCacheDtypeParameters`, or `muse_glimmer_1_5_nvfp4` — rejected because upstream `hyperflare-recipes` already has open PR `#571` for Muse Glimmer 1.5 and these helpers otherwise have no upstream caller.

## Decisions

1. **Three clean independent PRs instead of one combined or cross-repo linked PR**: None of the three PRs depends on another — each fixes an independent upstream defect and can be reviewed and merged independently on its own upstream `main`.
2. **Place `self.bias` in `planes` after validation in `QuantizedProjection.__init__`**: Prevents failed `QuantizedProjection` construction from polluting `NumericStorage`, matching `planes` registration for weights and scales.
3. **Gate `"none"` effort lowering on `renders_reasoning_effort()` and probe `"none"`/`"minimal"`**: Fixes Kimi K3/K3.1 thinking-off escalation (`"none"` -> `"low"`) and templates that natively accept `"none"`/`"minimal"`, without injecting no-op `"reasoning_effort"` keys into effort-agnostic templates.
4. **Reuse `add_generation_prompt=false` baseline renders in `json_template_support` and check `json_schema` suffix mutation too**: Eliminates redundant template renders during lazy probe initialization while ensuring both `response_format` and `json_schema` in `NON_FORMATTING_TEMPLATE_KEYS` stay prefix-invariance safe.

## Risks / Trade-offs

- [Upstream `main` moves before apply runs] → Fetch live `upstream/main` first and check `git log <recorded>..upstream/main` for any overlapping commits before cutting branches (`upstream-moves-mid-replay-refreeze`).
- [A Kimi K3/K3.1 test expects `reasoning_effort: "none"` to remain `'max'`] → Run full `helios` `--features server` test suite (or targeted protocol/frontend/kimi tests) on both branch and pristine base to catch any existing test asserting the old escalation behavior and update both test and `docs/api.md` cleanly.
- [CUDA `test_weight_metadata.py` cannot run on CPU-only check] → Run CPU tests on branch and base; run CUDA `test_weight_metadata.py` on local GPU if available or explicitly disclose CUDA test status in Recipes PR 1 body per `upstream-contribution-branch`.

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

Reviewer points recorded verbatim:
- "1. `Frontend::resolve_effort` probes only `low` through `max`, so `resolve_effort(&[\"none\", \"minimal\", \"low\"])` never selects `\"none\"` or `\"minimal\"` on Jinja templates accepting them; probe both and filter any effort matching `fallback` when `has_distinct` holds — `helios/src/frontend/mod.rs:1210-1222`, `helios/src/server/request.rs:779`" — ACCEPTED: extended `effort_levels` probe to include `"none"` and `"minimal"` and filter non-distinct `"none"`/`"minimal"`/`"medium"` against `fallback` — serves "Let's do all of them."
- "2. On templates ignoring both `enable_thinking` and `reasoning_effort`, `resolve_effort` still injects `\"low\"`, bypassing the prefix-invariance fast cache; gate fallback insertion on distinct effort rendering — `helios/src/server/request.rs:776-782`, `helios/src/frontend/mod.rs:1424-1448`" — ACCEPTED: added `renders_reasoning_effort()` backed by `has_distinct` and gated `"none"` fallback insertion on it — serves "Let's do all of them."
- "3. Update `docs/api.md` for `response_format` JSON-schema forwarding and Kimi K3 thinking-off behavior (currently documented as `max`), and check suffix mutation for `json_schema` too since `NON_FORMATTING_TEMPLATE_KEYS` lists it — `docs/api.md:770,809-810`, `helios/src/frontend/mod.rs:1152,1328-1337`" — ACCEPTED: added `docs/api.md:770,809-810` updates and `json_schema_alters_suffix` check to Core PR 1 — serves "Let's do all of them."
- "4. The Jinja `replace` test replaces `'x'` in text lacking `'x'`, hitting `replacements.is_empty()` without testing span rebuilding; cover real matches, ordinary `from`/`to`, `from=\"\"`, `count=0`, and shifted `hints` — `helios/src/frontend/jinja/tests.rs:665,705-706`, `helios/src/frontend/jinja/vm.rs:1032-1114`" — ACCEPTED: added dedicated unit tests in `helios/src/frontend/jinja/tests.rs` exercising every listed `replace` case — serves "Let's do all of them."
- "5. Record `self.bias` in `planes` after validation so rejected `QuantizedProjection` calls cannot mutate `NumericStorage`, and omit `workspace=None` from `PreparedPromptScoring` to avoid colliding with open PR `#328` — `hyperflare_recipes/components/linear.py:486,506,644-648`, `hyperflare_recipes/components/prompt_logprobs.py:228-236`" — ACCEPTED: moved `self.bias` recording into `planes` after validation and omitted `workspace=None` from `PreparedPromptScoring` — serves "First ensure that these are not already solved upstream"
- "6. Exclude fork-only `Effort::ResponsesMedium` from Core PR 1 (it alters Responses `\"medium\"`) and drop fork-only `test_direct_weight_loader_load_linear_forwards_scale_name` from Recipes PR 1 — `helios/src/server/protocol/decode.rs:660`, `tests/components/test_quantized_projection_bias.py:54-70`" — ACCEPTED: explicitly excluded both fork-only changes from the PR branches — serves "Is there anything that we patched while implementing Muse Glimmer 1.5 that warrants a PR?"
- "7. Do not rely only on monkeypatched `QuantizedProjection` tests; add bias coverage in `test_weight_metadata.py` and W4A16 scoring coverage in `test_prompt_projection_precision.py`, preserving `QuantizedProjection`'s `ValueError` under `native_dense_activations` — `tests/components/test_quantized_projection_bias.py:32-39`, `tests/components/test_weight_metadata.py:97`, `tests/recipes/test_glm53_nvfp4_draft.py:201`" — ACCEPTED: added real `test_weight_metadata.py` bias coverage and `test_prompt_projection_precision.py` W4A16 coverage alongside preserving `QuantizedProjection`'s `ValueError` — serves "Let's do all of them."
- "8. **Performance:** Reuse `add_gen=false` baseline and schema/object renders in `json_template_support`, skipping `add_gen=true` when `add_gen=false` already differs — `helios/src/frontend/mod.rs:1270-1337`" — ACCEPTED: reused `add_gen=false` baseline and probe renders and short-circuited `add_gen=true` suffix checks — serves "Let's do all of them."
- "9. **Correctness & Efficiency:** Replace per-match `v.piece(...).append(...)` allocations and linear `v_ordinary` scans with direct slicing and one advancing cursor over borrowed sorted ranges; avoid duplicate `exact`/`ordinary_result` checks when `method` delegates `\"replace\"` to `filter` — `helios/src/frontend/jinja/vm.rs:943,1022,1073-1091,1271,1357`" — ACCEPTED: switched `replace` to direct slicing + single advancing cursor over borrowed `v.ordinary()` ranges and removed duplicate `method` wrapping when delegating `"replace"` to `filter` — serves "Let's do all of them."
- "10. **Efficiency (W4A16):** Selecting `\"a16\"` in `PreparedPromptScoring` for uncalibrated `NVFP4LinearWeight` is minimal and matches `hyperflare_recipes/components/tether.py:31-35` — `hyperflare_recipes/components/prompt_logprobs.py:231-235`" — ACCEPTED: confirmed minimal approach and cited `tether.py` convention in Recipes PR 1 rationale — serves "Let's do all of them."
