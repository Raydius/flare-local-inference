# Handoff — speed-up-fork-base-move

**Objective.** Make the next fork base move faster and safer: a replay check, one gate script, a new `FORK.md` order and a landing rule.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

**Location.** Worktree `/home/rjdollete/dev/flare-local-inference.worktrees/rebase-speed-audit-vl4xiq`, branch `wt/rebase-speed-audit-vl4xiq`, at `07d9e5371`. The change directory is untracked; nothing is committed.

**Stage.** Planning is complete and passes `radflow-lint` and strict validation. No code is written, all five tasks are open, and no decision is open. Tasks 1.1 and 2.1 are ready and independent.

## State the artifacts do not hold

- Core `deploy` was made linear twice on 2026-12-23. The second time followed a `/rad-close` of a branch cut before the move, which had merged the old stack back in.
- `wt/restore-lost-fork-tests-wpujv8` now sits on the linear `07d9e5371`; its own session restores the lost tests and repairs `patch/03`. If `deploy` holds the old stack again, report it and do not repair it: each force-push had its own approval.
- That session may move `deploy` and local `patch/03` at any time, so recheck both before task 1.2.
- Backup tags on origin in both forks: `backup/pre-rebase-20261223-deploy` and `backup/pre-linear-20261223-deploy`; core also has `backup/pre-relinear-20261223-deploy`.
- Working prototype of the short report: `/tmp/rebase-audit-vl4xiq/proto.py REPO OLD_BASE OLD_TIP NEW_BASE NEW_TIP` (0.5 s). At `997d3d777` it gave 5 lost definitions, 4 files with lost fork lines and 3 lost upstream lines. It is a reference, not code to copy in as a second script; `/tmp` may be cleared.
- Counting definitions instead of comparing names gave three false names (`FixtureDirectory`, `drop`, `pattern`), so names are compared.

## Limits on the next action

- Commit, push or land only when the operator asks. Commits need the personal audit in `docs/design-review.md`; never copy a trailer or digest from anywhere.
- A delegated task must carry the absolute path of `.agents/skills/repo-prose/SKILL.md` and require the delegate to follow it.

## Resume prompt

```text
/rad-apply speed-up-fork-base-move

Work in /home/rjdollete/dev/flare-local-inference.worktrees/rebase-speed-audit-vl4xiq on branch wt/rebase-speed-audit-vl4xiq. First read openspec/changes/speed-up-fork-base-move/handoff.md there, then the Stated Requirements in proposal.md beside it.

Planning is complete; no code is written and no decision is open. Implement the five tasks: 1.1 the replay check and 2.1 the gate script are independent, 1.2 and 2.2 prove them on recorded data, and 3.1 updates FORK.md, README.md and docs/TODO.md.

The operator is serving a model on this host: start no image build, no full gate and no whole suite. Do not touch the lost tests' files, any patch/* branch, deploy, or another worktree. Do not commit or push unless asked.
```
