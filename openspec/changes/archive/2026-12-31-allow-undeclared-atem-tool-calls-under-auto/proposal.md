# Allow parseable undeclared ATEM tool calls under tool_choice: "auto"

Tier: 2
Type: bug

## Stated Requirements

- "Allow parseable undeclared ATEM tool calls under tool_choice: \"auto\" instead of aborting with \"recipient names an unavailable tool\""
- "First check existing `deploy` commits, fork patch branches, and upstream PRs so we do not duplicate existing work."
- "Under `tool_choice: \"auto\"`, allow parseable ATEM tool frames naming an undeclared recipient/invocation to pass through as normal tool-call events so `encode.rs` returns them to the client (and continues enforcing non-Auto `tool_choice` values: `required`, `named`, `allowed`)."
- "Keep `name.name` doubled-name normalization (PR #1291)."
- "Keep recipient-vs-invocation mismatch errors (`recipient_and_invocation_must_name_the_selected_tool`) and ambiguous dotted-name errors (`ambiguous_bare_namespaced_dotted_name_does_not_fall_through_to_doubled_collapse`)."
- "Keep `tool_choice: \"none\"`, `\"required\"`, `Named`, and `Allowed` rejection behavior intact."
- "Keep `helios/model-contract.md` and `docs/api.md` consistent with the behavior."
- "Add unit and server/protocol tests covering `tool_choice: \"auto\"` with an undeclared ATEM recipient (both with declared tools present and with `tools: []`), verifying it streams as a parseable tool call while `required`/`named` still reject it."

## Root Cause

architectural-shortcoming: `docs/api.md:622-623` specifies that `tool_choice: "auto"` returns parseable undeclared tool calls and `helios/src/server/protocol/encode.rs:731-743` enforces declared-tool checks only when `self.tool_choice != ToolChoice::Auto`, but `OutputConfig` (`helios/src/output/pipeline.rs:19-24`) carries no `tool_choice` / undeclared-tool allowance signal from `prepare_inference` (`helios/src/server/request.rs:459-484`). Consequently, `OutputPipeline::new` constructs `RecipientOutput::new(config.content, config.control_tokens)` (`helios/src/output/pipeline.rs:112`) without knowing whether `tool_choice` is `Auto`, and `RecipientOutput` unconditionally rejects any undeclared tool or empty tool catalog in `State::Header` (`helios/src/output/recipient.rs:146-156`) and in `parse_calls` (`helios/src/output/recipient.rs:247-254`), aborting the stream mid-response before `encode.rs:741` can run. In addition, `resolve_atem_tool` (`helios/src/output/recipient.rs:302-313`) collapses `ToolLookup::Ambiguous` and `ToolLookup::NotFound` into a single `Option::None`, so allowing undeclared tools without preserving the 3-way distinction would mask ambiguous bare namespaced tool matches.

## Blast Radius

1. `helios/src/output/recipient.rs:144-164` — `RecipientOutput::drain` (`State::Header`) unconditionally rejects `self.tools.is_empty()` and `resolve_atem_tool(...) == None` with `"recipient names an unavailable tool"`, and checks `"" => return Err("recipient header is empty")` only after that guard.
2. `helios/src/output/recipient.rs:243-256` — `RecipientOutput::parse_calls` unconditionally rejects calls where `resolve_tool_name(&self.tools, name).is_none()` even when `tool_choice` is `Auto`.
3. `helios/src/output/recipient.rs:302-313` — `resolve_atem_tool` returns `Option<(&str, &Value)>`, conflating `ToolLookup::Ambiguous` with `ToolLookup::NotFound` in both exact lookup and doubled-name collapse.
4. `helios/src/output/recipient.rs:325-397` — `parse_atem` resolves `<atem:invoke name="...">` via `resolve_atem_tool`; must reject `Ambiguous` while allowing `NotFound` to flow to `parse_calls` (with `function = None`, keeping untyped parameters as strings via `chatml::parameter_value`).
5. `helios/src/output/pipeline.rs:19-24` and `helios/src/output/pipeline.rs:112` — `OutputConfig` and `OutputPipeline::new` lack the undeclared-tool allowance signal to configure `RecipientOutput`.
6. `helios/src/model/prompt.rs:556-565` — `prepare_output_state` constructs `crate::output::OutputConfig` (the sole production constructor of `OutputConfig`).
7. `helios/src/server/request.rs:428-484` — `prepare_inference` configures `output` from `request.tool_choice` (`ToolChoice::Auto` vs `None`/`Required`/`Named`/`Allowed`) and is the owning layer to set `allow_undeclared_tools` on `OutputConfig` (matching `allow_undeclared: request.tool_choice == ToolChoice::Auto` at `helios/src/server/request.rs:585`), and also strips `"namespace"` metadata from ambiguous namespaced tools in `out.content.tools` (`477-484`), defeating `lookup_tool_function`'s `ToolLookup::Ambiguous` guard in production unless ambiguous siblings present together retain `"namespace"`.
8. `helios/src/server/protocol/encode.rs:716-743` — protocol encoder allows undeclared `Event::ToolBegin` under `ToolChoice::Auto` and rejects undeclared/mismatched calls under `Required`, `Named`, and `Allowed`; add an explicit `ToolChoice::None` rejection guard (matching `helios/src/server/grpc.rs:1766-1771`) so declared tools emitted under `ToolChoice::None` cannot slip past `resolved.is_none()`.
9. `helios/src/server/grpc.rs:1765-1785` — gRPC `apply_parsed_events` already enforces `ToolChoice::None`, `Named`, and `Allowed` while allowing `Auto`; inherits `output_config` from `prepare_inference` (`helios/src/server/grpc.rs:2188`).
10. `helios/src/server/protocol/tests.rs:6080-6154`, `helios/src/server/protocol/decode.rs:4950-5250`, `helios/tests/deepseek_output.rs:135`, `helios/tests/glm_frontend.rs:223`, and `helios/tests/reasoning_delimiters.rs:98` — server/protocol ATEM test suites (add end-to-end tests for `tool_choice: "auto"` with declared tools and `tools: []`, non-`auto` rejection, and ambiguous bare namespaced rejection) plus test files constructing `pipeline::OutputConfig` struct literals.
11. `helios/model-contract.md:563-581` and `docs/api.md:622-645` — `helios/model-contract.md` currently describes ATEM recipients as registered-only and must document `tool_choice: "auto"` undeclared-recipient passthrough alongside preserved disambiguation and non-`auto` rejection; `docs/api.md:622-623` already states `"auto" (returns parseable undeclared tool calls)` and stays consistent.
12. `openspec/debug/atem-recipient-tool-errors.md:17` — existing debug ledger documenting this discrepancy between `docs/api.md` and `recipient.rs`.
13. grepped `RecipientOutput::new` across `helios/src/` — only `helios/src/output/pipeline.rs:112` and two test helpers in `helios/src/output/recipient.rs:409,716` call it; no other production sites exist.
14. grepped `deploy` commits (`ba36917a0`), local `patch/*` and `pr/*` branches, `upstream/main` (`457614a19`), and `NVIDIA/hyperflare-inference` PRs (`#1291`, `#1313`, `#1322`, `#1365`, `#1510`) for `recipient`, `ATEM`, and `unavailable tool` — no existing commit, fork branch, or upstream PR implements undeclared ATEM tool-call passthrough under `tool_choice: "auto"`.
15. `openspec/lessons.md:50` and `openspec/lessons.md:82` — consulted `check-upstream-for-the-fix-before-writing-it` and `read-upstreams-contribution-rules-before-planning-a-pr`.

## Why

Live coding-agent sessions against Muse Glimmer 1.5 (`ToolParserKind::Atem`) abort mid-stream with HTTP 500 / `server_error` (`"recipient names an unavailable tool"`) whenever the model emits visible narration followed by a parseable ATEM tool call naming an undeclared tool under `tool_choice: "auto"`. Because text has already streamed, clients skip retry and terminate the turn instead of returning a recoverable `"Tool <name> not found"` tool error to the model.

## What Changes

- Carry an explicit `allow_undeclared_tools: bool` configuration from `prepare_inference` (`request.tool_choice == ToolChoice::Auto`) through `OutputConfig` and `OutputPipeline::new` into `RecipientOutput`.
- Preserve 3-way tool lookup (`Found`, `Ambiguous`, `NotFound`) in `resolve_atem_tool` so ambiguous bare namespaced tools are always rejected while `NotFound` recipients and invocations pass through as normal tool calls when `allow_undeclared_tools` is enabled.
- Preserve recipient-vs-invocation matching, single-invocation-per-frame enforcement, empty-recipient rejection, doubled-name (`name.name`) normalization, and strict rejection under `tool_choice` `none`, `required`, `named`, and `allowed`.
- Update `helios/model-contract.md` (and verify `docs/api.md`) to match the resulting ATEM behavior, and add focused unit and server/protocol regression tests.

## Capabilities

### New Capabilities

- `atem-undeclared-tool-calls`: ATEM recipient-header tool parser and server pipeline behavior for parseable undeclared tool calls under `tool_choice: "auto"`, preserving ambiguity rejection, recipient-invocation agreement, doubled-name normalization, and non-`auto` enforcement.

### Modified Capabilities

- None.

## Impact

- Serving-only Rust change in `helios/` (`output/recipient.rs`, `output/pipeline.rs`, `model/prompt.rs`, `server/request.rs`, and test modules) plus `helios/model-contract.md`.
- No core format, Protobuf, captured CUDA graph, kernel, or scheduler changes; existing exported cores work without re-export.
