# Handoff — allow-undeclared-atem-tool-calls-under-auto

**Objective.** Allow parseable undeclared ATEM tool calls under `tool_choice: "auto"` instead of aborting mid-stream with `"recipient names an unavailable tool"`.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Location and Stage

- Worktree: `/home/rjdollete/dev/flare-local-inference.worktrees/tool-bug-fix-41cqpu`
- Branch / base: `wt/tool-bug-fix-41cqpu` at `ba36917a0` (`deploy`)
- Change: `openspec/changes/allow-undeclared-atem-tool-calls-under-auto` (Tier 2 `bug`, `architectural-shortcoming`, `Concurrency: graph`)
- Stopping point: Planning complete (`proposal.md`, `specs/atem-undeclared-tool-calls/spec.md`, `design.md`, `tasks.md` validated clean); no repository source files edited yet.

## Essential State for Apply

- Duplicate-work check complete against `deploy` (`ba36917a0`), local `patch/*` and `pr/*` branches, `upstream/main` (`457614a19`), and upstream PRs (`#1291`, `#1313`, `#1322`, `#1365`, `#1510`): none implement undeclared ATEM passthrough under `auto`.
- Task graph: `1.1` (`pipeline::OutputConfig.allow_undeclared_tools`, `recipient.rs` 3-state `AtemToolLookup`, 13 `OutputConfig` struct-literal files, unit tests) and `1.3` (`helios/model-contract.md` and `docs/api.md` consistency) are ready in parallel; `1.2` (`request.rs` wiring + production ambiguous-namespace preservation, `encode.rs` `ToolChoice::None` guard, server/protocol tests) depends on `1.1`.
- Targeted `Verify:` commands put the test filter directly after `cargo test` to satisfy `radflow-lint` `suite_focus` (`suite_budget: 0`).
- Repo rules: follow `docs/core-principles.md`, `docs/design-review.md`, and `.agents/skills/repo-prose/SKILL.md` (pass its absolute path to any subagent worker); serving-only Rust + docs change with no core/Protobuf/graph/kernel/scheduler edits.
- Re-check `git status` and `tasks.md` before editing; do not implement items marked `declined: not requested` in `design.md` unless the operator adds them.

## Resume Prompt

```text
/rad-apply allow-undeclared-atem-tool-calls-under-auto

Read openspec/changes/allow-undeclared-atem-tool-calls-under-auto/handoff.md first (worktree /home/rjdollete/dev/flare-local-inference.worktrees/tool-bug-fix-41cqpu on branch wt/tool-bug-fix-41cqpu). Planning is complete and no code edits have started; begin implementing the open Concurrency: graph tasks (1.1 and 1.3 ready, then 1.2) and verify each task with its targeted Verify: command.
```
