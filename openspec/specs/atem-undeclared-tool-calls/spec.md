# atem-undeclared-tool-calls Specification

## Purpose

Defines Helios's observable ATEM recipient-header tool-calling behavior when a model emits parseable tool frames naming undeclared tools under `tool_choice: "auto"` versus restricted tool-choice modes (`none`, `required`, named, and allowed).

## Requirements

### Requirement: Undeclared ATEM tool calls pass through under `tool_choice: "auto"`
When `tool_choice` is `"auto"`, Helios SHALL parse well-formed ATEM recipient-header tool frames (`<|start|>assistant to=RECIPIENT<|message|><atem:function_calls><atem:invoke name="...">...</atem:invoke></atem:function_calls><|eom|>` or closed at EOS) that name an undeclared tool and emit them as normal tool-call events (`tool_calls` on Chat Completions, `tool_use` on Messages, `function_call` on Responses) rather than aborting with a server error. This behavior SHALL apply both when declared tools are present in the request and when the request declares no tools (`tools: []` or omitted), and for both named recipients (`to=<undeclared>`) and the generic tool recipient (`to=tool`). Parameters of an undeclared tool call SHALL be preserved as JSON strings because no parameter schema is declared.

#### Scenario: Undeclared named recipient with declared tools present under auto
- **WHEN** a request with `tool_choice: "auto"` and declared tools (such as `lookup`) produces visible narration followed by `<|start|>assistant to=web_search<|message|><atem:function_calls><atem:invoke name="web_search"><atem:parameter name="query">rust</atem:parameter></atem:invoke></atem:function_calls><|eom|>`
- **THEN** the response streams the narration followed by a parseable tool call named `web_search` with arguments `{"query":"rust"}` and finishes with `tool_calls` / `tool_use` / `completed` without a 500 error

#### Scenario: Undeclared named recipient with empty tools under auto
- **WHEN** a request with `tool_choice: "auto"` and `tools: []` (or no `tools` field) produces `<|start|>assistant to=recall<|message|><atem:function_calls><atem:invoke name="recall"><atem:parameter name="topic">deploy</atem:parameter></atem:invoke></atem:function_calls><|eom|>`
- **THEN** the response returns a parseable tool call named `recall` with arguments `{"topic":"deploy"}` without aborting with `"recipient names an unavailable tool"`

#### Scenario: Generic tool recipient with undeclared invocation under auto
- **WHEN** a request with `tool_choice: "auto"` (with declared tools or `tools: []`) produces `<|start|>assistant to=tool<|message|><atem:function_calls><atem:invoke name="web_fetch"><atem:parameter name="url">https://example.com</atem:parameter></atem:invoke></atem:function_calls><|eom|>`
- **THEN** the response returns a parseable tool call named `web_fetch` with arguments `{"url":"https://example.com"}`

### Requirement: Disambiguation, recipient agreement, and doubled-name normalization remain enforced
Across all `tool_choice` modes, Helios's ATEM recipient-header parser SHALL preserve exact-match precedence, unambiguous bare-name resolution to declared namespaced tools (`namespace__name`), doubled-name (`name.name` -> `name`) normalization for registered tools, rejection of ambiguous bare namespaced tool names, rejection of empty recipient headers, rejection of multi-invocation frames, and rejection of frames whose recipient header and `<atem:invoke name="...">` disagree after normalization. Beyond these enumerated structural checks, well-formedness of undeclared tool arguments is bounded to valid ATEM parameter tags and JSON string serialization under the existing 1 MiB parser buffer bound.

#### Scenario: Recipient and invocation mismatch is rejected under auto
- **WHEN** a request with `tool_choice: "auto"` produces `to=web_search` paired with `<atem:invoke name="lookup">` or `to=lookup` paired with `<atem:invoke name="web_search">` or `to=web_search` paired with `<atem:invoke name="web_fetch">`
- **THEN** parsing fails with a recipient-invocation mismatch error instead of emitting a tool call

#### Scenario: Ambiguous bare namespaced dotted name is rejected under auto
- **WHEN** declared tools include `a__lookup.lookup`, `b__lookup.lookup`, and `lookup` under `tool_choice: "auto"` and the model emits `to=lookup.lookup` or `to=tool` with `<atem:invoke name="lookup.lookup">`
- **THEN** parsing fails as ambiguous rather than collapsing to `lookup` or passing `lookup.lookup` through as an undeclared tool

#### Scenario: Doubled bare tool name normalization is preserved
- **WHEN** `lookup` is declared with typed parameters and the model emits `to=lookup` with `<atem:invoke name="lookup.lookup">` (or `to=lookup.lookup` with `<atem:invoke name="lookup">`)
- **THEN** the tool call normalizes to `lookup` and applies `lookup`'s declared parameter schemas

#### Scenario: Empty recipient header is rejected under auto
- **WHEN** a request with `tool_choice: "auto"` produces `<|start|>assistant to=<|message|>...`
- **THEN** parsing fails with `"recipient header is empty"`

### Requirement: Non-auto `tool_choice` modes continue to reject undeclared and disallowed ATEM tool calls
When `tool_choice` is `"none"`, `"required"`, named (`{"type":"function","function":{"name":"..."}}`), or allowed (`allowed_tools`), Helios SHALL reject any ATEM tool frame naming an undeclared or disallowed tool with an error (HTTP 500 or terminal SSE error) and SHALL NOT emit the disallowed tool call.

#### Scenario: Required and named choices reject undeclared ATEM recipients
- **WHEN** a request specifies `tool_choice: "required"` or `tool_choice: {"type":"function","function":{"name":"lookup"}}` and the model emits `to=web_search` with `<atem:invoke name="web_search">` (or `to=tool` with `<atem:invoke name="web_search">`)
- **THEN** Helios rejects the frame with an error instead of returning `web_search`

#### Scenario: None and allowed choices reject disallowed ATEM recipients
- **WHEN** a request specifies `tool_choice: "none"` or `tool_choice` restricted to an allowed subset excluding `web_search` and the model emits an ATEM tool call for `web_search` (or any declared tool under `"none"`)
- **THEN** Helios rejects the frame with an error instead of returning a tool call
