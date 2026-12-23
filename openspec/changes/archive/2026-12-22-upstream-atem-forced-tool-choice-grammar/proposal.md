# Submit upstream Helios PR constraining forced tool_choice during generation for ToolParserKind::Atem

Tier: 2
Type: bug

## Stated Requirements

- "/rad-propose Capture both so that we have them both documented but then we will right now only tackle the toolparserkind forced grammars"
- Not included: ATEM missing-`</atem:parameter>` boundary recovery and `recipient.rs` `"auto"` diagnostics (documented in `openspec/debug/atem-recipient-tool-errors.md` under Issue B) — "we will right now only tackle the toolparserkind forced grammars"

## Root Cause

missing-edge-case: `compiles_forced_tool_choice` (`helios/src/grammar/strict.rs:50-65`) and `compile_presented_strict_tools` (`helios/src/grammar/strict.rs:2589-2613`) omit `ToolParserKind::Atem` (documented alongside deferred Issue B in `openspec/debug/atem-recipient-tool-errors.md:14`), so non-strict requests with `tool_choice: "required"`, `ToolChoice::Named(_)`, or `ToolChoice::Allowed { required: true, .. }` on ATEM models (Muse Glimmer 1.5, Muse Spark) bypass generation-time grammar enforcement in `helios/src/server/request.rs:423-486`, allowing unconstrained decoding to emit undeclared `to=...` headers (`helios/src/output/recipient.rs:148,152`), prose/EOS exits, or unclosed `<atem:parameter>` tags (`helios/src/output/recipient.rs:380`).

## Blast Radius

1. `helios/src/grammar/strict.rs:50-65` — `compiles_forced_tool_choice` returns `false` for `ToolParserKind::Atem` instead of allowing `RecipientHeader | RecipientFrame | Reasoning` starts (matching `ToolParserKind::TmlJson`).
2. `helios/src/grammar/strict.rs:2589-2613` — `compile_presented_strict_tools` lacks a `ToolParserKind::Atem` arm for wire-only forced `tool_choice` (`plan.require_call` with no `ToolConstraint::StrictSchema`, preserving the existing rejection of `strict: true` tool schemas tested at `helios/src/grammar/strict.rs:4455-4468`).
3. `helios/src/grammar.rs:350-396` — `compile_recipient` builds ATEM recipient-header rules (`<|start|>`, `<|message|>`, `<|eom|>`, `to=self`, `to=commentary`, `to=<name>`, `to=tool`, `<atem:function_calls>`, `<atem:invoke name="...">`) whose framing conventions and well-formed parameter tag grammar inform the forced ATEM compiler.
4. `helios/src/server/request.rs:423-486` — calls `compiles_forced_tool_choice` and builds `ToolGrammarPlan` for `require_call` requests; check opt-out guards (`raw`, `token_stops`, `ignore_eos`, `continuation`) and interaction with `AnswerConstraint` (`Json`, `JsonObject`, `Lark`).
5. `helios/src/server/protocol/decode.rs:4403` — existing `#1281` forced `tool_choice` regression tests (`forced_non_strict_tools_preserve_stops_and_continuations`, `forced_free_tools_use_only_compatible_tag_grammars`, `forced_tool_choice_still_rejects_invalid_answer_schemas_and_lark_grammars`); add ATEM forced `required`, `named`, `allowed{required:true}`, `parallel_tool_calls: false`, optional `to=self`/`to=commentary` reasoning, opt-out preservation, `strict: true` rejection preservation, and `response_format`/`Lark` validation tests.
6. `docs/api.md:581-588` — documents which tool syntaxes constrain `required` and `named` `tool_choice` during generation; add ATEM alongside Qwen/ChatML, GLM, TMLv0, and `DELIMITED_ARGS_JSON` with its non-frame start opt-outs.
7. `openspec/debug/atem-recipient-tool-errors.md:14` — documents both ATEM Issue A (forced `tool_choice` grammar, tackled here) and Issue B (`recipient.rs` missing-`</atem:parameter>` recovery + diagnostics, deferred).
8. `openspec/specs/upstream-contribution-branch/spec.md:1` — governs clean `pr/*` branch extraction on `NVIDIA/hyperflare-inference` `upstream/main` (`beeae16a6`), personal `Audit-Attestation:` + `Design-Signed-Off-By:` trailers, pristine-base validation, and PR evidence disclosures.
9. grepped `ToolParserKind::Atem` across `helios/src/` and open PRs on `NVIDIA/hyperflare-inference` — no open PR adds forced `tool_choice` grammar compilation for `ToolParserKind::Atem` (`#1313` touches `recipient.rs` + `model-contract.md`; `#1322` touches template lowering; `#1306` touches tokenizer/preload).
10. grepped `openspec/lessons.md` headings — consulted: `read-upstreams-contribution-rules-before-planning-a-pr`, `check-upstream-for-the-fix-before-writing-it`, and `upstream-moves-mid-replay-refreeze`.
