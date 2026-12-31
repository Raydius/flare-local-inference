<!-- Written by /rad-verify. Archive blocks while absent or FAIL. -->
# Verification — allow-undeclared-atem-tool-calls-under-auto

## Verdict: PASS
Date: 2026-12-31
Tier: 2
Tree: 18e2fc721080f52ad320f7f7b003bbe6a579623b

## Findings
- helios/src/output/recipient.rs:272 — When `allow_undeclared_tools` is enabled and an undeclared named recipient disagrees with `<atem:invoke name="...">`, `parse_calls` returns `"ATEM invocation does not match its registered tool recipient"` even though neither name is registered. (low)
  Dimension: Reviewed
- helios/src/server/request.rs:485-506 — When two namespaced tools share a bare name and one is excluded from `out.content.tools` by `defer_loading: true` under `ToolChoice::Auto`, `remaining_bare_counts` drops to `1` so the remaining sibling omits `"namespace"` and a bare ATEM recipient passes through as undeclared rather than rejecting as ambiguous. (low)
  Dimension: Reviewed
