# Rebase and narrow PR #1283 to response_format JSON-schema forwarding on upstream/main

Tier: 2
Type: bug

## Stated Requirements

- "What is the current state of PR1283?"
- "I have finished the deploy rebase, was there any learning from that which would impact fixing this PR?"
- "Is there anything in upstream/main that invalidates this approach?"
- "what is the recommended path forward?"
- "yes"

## Root Cause

missing-edge-case: `upstream/main` (`651d2b764..61fd2279f`) merged `#1294` (wrapping `template_inputs` constraint lowering in `if !preserve_prefix_choice`) and `#1336` (replacing `effort_levels` with `TemplateEfforts` and establishing `reasoning_effort: "none"` as `enable_thinking = false` without effort substitution across HTTP, gRPC, and `GetCapabilities`), leaving PR #1283 (`fe255fe2f`) conflicting in both `helios/src/frontend/mod.rs:1250` and `helios/src/server/request.rs:711` and semantically colliding with `#1336` on `"none"` lowering.

## Blast Radius

1. `helios/src/frontend/mod.rs:1250` — retain `probe_bracketed`, `JsonTemplateSupport` (`response_format_json_schema`, `json_schema_alters_suffix`, `response_format_alters_suffix`), `renders_response_format_json_schema()`, and the conservative `generation_prompt_is_prefix_invariant` check (`helios/src/frontend/mod.rs:1400`) while dropping PR #1283's `EffortTemplateSupport` and `enable_thinking_sensitive` hunks so `#1336`'s `TemplateEfforts` remains untouched.
2. `helios/src/server/request.rs:711` — retain only the `else if schema.is_object() && frontend.renders_response_format_json_schema()` branch inside `#1294`'s `if !preserve_prefix_choice` block and drop the thinking-off effort-lowering branch.
3. `helios/src/server/protocol/decode.rs:4099` — replace the combined Kimi3.1 + effort-lowering unit tests on the PR branch with tests focused on Kimi3.1 object/boolean `response_format` JSON-schema forwarding, `response_format` / `json_schema` suffix prefix-invariance, and `#1294`'s `ToolChoice::Allowed` prefix preservation.
4. `docs/api.md:770` — keep only the native `response_format` JSON-schema mapping documentation for object schemas and drop the `reasoning_effort` thinking-off lowering prose that conflicts with `#1336`.
5. grepped `response_format` across `upstream/main:helios/src/` and `upstream/main:docs/api.md` and queried open PRs on `NVIDIA/hyperflare-inference` (`response_format OR json_schema`) — no other open PR or landed upstream commit implements Jinja `response_format` JSON-schema mapping probing or suffix prefix-invariance; upstream `#1275` already landed the Linux `engram.rs` test-arity fix and `b55f58a3a` updated `docs/design-review.md` and `.githooks/commit-msg` to require ordered four-part headings plus personal agent attestation and staged checklist/tree digests.

## Why

Upstream pull request `NVIDIA/hyperflare-inference#1283` (`pr/helios-jinja-response-format-and-none-effort`, head `fe255fe2f`) has merge conflicts in `helios/src/frontend/mod.rs` and `helios/src/server/request.rs` against `upstream/main` (`61fd2279f`), carries a 7-day `flare-autobot` auto-close warning posted `2026-12-22T19:55Z`, and has its `reasoning_effort: "none"` lowering half directly contradicted by upstream `#1336` (`d4d904ed8`). Narrowing PR #1283 to native `response_format` JSON-schema forwarding and conservative suffix prefix-invariance, rebasing cleanly onto `upstream/main`, validating with unpatched `cargo test` against a pristine baseline, and re-auditing commit metadata against `b55f58a3a` restores clean mergeability with zero architectural conflict while `deploy` (`v0.7.8-r1`, `f96c2903d`) keeps the fork's guarded `"none"` lowering locally.

Consulted lessons: `openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr`, `openspec/lessons.md#judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `openspec/lessons.md#upstream-moves-mid-replay-refreeze`.

## What Changes

- Fetch latest `upstream/main`, inspect its tip and `docs/design-review.md`, and prepare a clean rebase of `pr/helios-jinja-response-format-and-none-effort` (in its dedicated sibling worktree) plus a temporary pristine `upstream/main` baseline worktree, keeping `openspec/` strictly out of the upstream PR branch.
- Keep only the native `response_format` JSON-schema forwarding and conservative suffix prefix-invariance hunks across `helios/src/frontend/mod.rs`, `helios/src/server/request.rs`, `helios/src/server/protocol/decode.rs`, and `docs/api.md`, placing the `response_format` lowering inside `if !preserve_prefix_choice` and leaving `#1336`'s `TemplateEfforts` and `reasoning_effort` behavior completely untouched.
- Run baseline-relative CPU validation (`cargo test --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server --lib` on `frontend::tests`, `server::protocol::decode::`, and `tests/deepseek_requests.rs` — unpatched, since `#1275` fixed `engram.rs` on `upstream/main`) on both the rebased branch and the pristine `upstream/main` baseline worktree.
- Personally audit the full staged diff against `upstream/main:docs/design-review.md` and `.agents/skills/repo-prose/SKILL.md`, commit one clean commit accepted by `upstream/main`'s `.githooks/commit-msg` (ordered four-part headings, personal agent attestation and sign-off computed directly from the staged checklist and staged tree, plus `Signed-off-by: Ray Dollete <ray@raydollete.com>`), force-push `pr/helios-jinja-response-format-and-none-effort` to `origin`, update PR #1283's title and description (preserving `Discord: djRadRacer` and explaining the post-`#1336` scope trim), and remove the temporary baseline worktree.

## Capabilities

### New Capabilities

### Modified Capabilities

- `upstream-contribution-branch`: Narrowing and rebasing upstream PR #1283 (`pr/helios-jinja-response-format-and-none-effort`) onto `upstream/main` (`61fd2279f`) with `b55f58a3a` commit-attestation compliance and unpatched baseline-relative CPU validation.

## Impact

- Upstream PR branch `pr/helios-jinja-response-format-and-none-effort` (`NVIDIA/hyperflare-inference#1283`): 4 files (`helios/src/frontend/mod.rs`, `helios/src/server/request.rs`, `helios/src/server/protocol/decode.rs`, `docs/api.md`); zero Protobuf, scheduler, or CUDA-graph changes.
- Local fork branch `deploy` (`v0.7.8-r1`): unchanged (keeps `f96c2903d` guarded `"none"` lowering locally); `README.md` PR #1283 description can be updated on `deploy` after the PR updates.
