# Handoff — upstream-atem-forced-tool-choice-grammar

## Objective and location

Submit an upstream PR on `NVIDIA/hyperflare-inference` (`upstream/main`, last fetched `beeae16a6`) adding decode-time forced `tool_choice` (`required`, `named`, `allowed{required:true}`) grammars for `ToolParserKind::Atem`.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

- Repo root: `/home/rjdollete/dev/flare-local-inference` (on `deploy`; PR worktree is not yet created).
- Active change: `openspec/changes/upstream-atem-forced-tool-choice-grammar/` (`Tier: 2`, `Type: bug`, `skip_specs: true`).

## Stage and stopping point

- Planning is complete (`proposal.md`, `design.md` with 9-point blind `rad-design-reviewer` reconciliation, `tasks.md` with 6 open tasks; `radflow-lint` clean).
- Zero implementation tasks have started; `pr/atem-forced-tool-choice-grammar` worktree does not exist yet.
- Deferred companion issue (Issue B: `recipient.rs` missing-`</atem:parameter>` recovery and `"auto"` diagnostics) is documented in `openspec/debug/atem-recipient-tool-errors.md` and excluded from this change.

## Workspace state and constraints

- Untracked in core repo (`deploy`): `openspec/changes/upstream-atem-forced-tool-choice-grammar/`, `openspec/debug/atem-recipient-tool-errors.md`, and archived `openspec/changes/archive/2026-12-22-upstream-muse-glimmer-1m-context/` (not yet closed/committed).
- Unrelated sibling repo state: `/home/rjdollete/dev/hyperflare-recipes/README.md:36` has an uncommitted PR `#654` link edit on `deploy`; leave untouched unless asked.
- Live Muse Glimmer 1.5 server container `e4a89af6d0dd` (`:8100` behind console router `:8000`) is running; do not stop or disrupt it.
- Upstream commit rules (`upstream/main:docs/design-review.md`): personal independent audit just before committing, four ordered headings, `Signed-off-by: Ray Dollete <ray@raydollete.com>`, `Audit-Attestation:` + `Design-Signed-Off-By:` (`design-review=` and `tree=`), and `Discord: djRadRacer` on the PR. Task 6 pauses for operator approval before pushing or opening the PR.

## Resume prompt

```text
/rad-apply upstream-atem-forced-tool-choice-grammar

Read openspec/changes/upstream-atem-forced-tool-choice-grammar/handoff.md first (then proposal.md ## Stated Requirements), recheck live NVIDIA/hyperflare-inference upstream/main freshness and open PRs in Task 1, and implement Tasks 1-5 on an isolated pr/atem-forced-tool-choice-grammar worktree before pausing at Task 6 for operator approval to push and open the PR.
```
