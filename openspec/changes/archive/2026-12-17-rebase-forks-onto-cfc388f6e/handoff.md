# Handoff — rebase-forks-onto-cfc388f6e

**Objective.** Move both forks (`Raydius/flare-local-inference` and `Raydius/hyperflare-recipes`) onto `upstream/main` (`v0.7.5-r1`), renumber Elephant-1 `block_end_marker` to `FrontendContract` field `12`, cherry-pick PR #1207 (`ac387611c`) on top of the replayed core stack, gate both forks, and hand off `local/flare-ignition:0.7.5-r1`.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Location and stopping point

- **Worktree / branch:** `/home/rjdollete/dev/flare-local-inference.worktrees/kv-ext-bug-2jblkr` on `wt/fork-kv-extend-embedding-fix` at `65f53199b` (`deploy`).
- **Change:** `openspec/changes/rebase-forks-onto-cfc388f6e` (Tier 3, `skip_specs: true`).
- **Stage:** Planning complete (`proposal.md`, `design.md` with blind design review and bomb-squad audit, `tasks.md` with `Concurrency: graph`; `radflow-lint` clean). Zero tasks executed (`0/9`); next step is `/rad-apply` starting at task 1.1.

## Essential state to preserve

- **Frozen refs (re-check in task 1.1):** core `B=c9c0c3641` → `T=cfc388f6e`, Glimmer `G=a7d56b87a` (`pr/muse-glimmer`), PR #1207 `P=ac387611c` (local branch `pr/fix-kv-extend-embedding-double-count`, pushed to `origin`, open at `NVIDIA/hyperflare-inference#1207`), recipes `R1=58c86ad8` → `R2=5baddad9`, FlashInfer `03328b4a` → `F=5a4d39ed`.
- **Workspace state:** Only untracked `openspec/changes/rebase-forks-onto-cfc388f6e/` exists in the core worktree; `deploy` is untouched in both core (`65f53199b`) and recipes (`7dd9f465`). The recipes worktree (`~/dev/hyperflare-recipes.worktrees/fork-kv-extend-embedding-fix`) is created in task 1.1.
- **Container quirk:** Do not mount `/tmp` paths for container build outputs (bind mounts under `/tmp` appear root-owned inside `local/flare-rust-ci`); use `~/models/.cache/rebase-cfc388f6e/` or `$HOME/.cache/` instead.
- **Standing boundaries:** CPU-only containers (`--memory 14g --ulimit memlock=-1:-1 --shm-size 8g`); never run `python -m scripts.scheduling_sim.learning`; never start a GPU export, edit console profiles, or move `deploy` / tag `v0.7.5-r1` before the operator's served report. Recheck mutable git/task state before acting.

## Resume prompt

```text
/rad-apply rebase-forks-onto-cfc388f6e

First read `openspec/changes/rebase-forks-onto-cfc388f6e/handoff.md` and `openspec/changes/rebase-forks-onto-cfc388f6e/proposal.md` (`## Stated Requirements`), then verify git state in `/home/rjdollete/dev/flare-local-inference.worktrees/kv-ext-bug-2jblkr` (`wt/fork-kv-extend-embedding-fix`) and start task 1.1 (re-fetching `upstream/main` in both forks and FlashInfer before replaying).
```
