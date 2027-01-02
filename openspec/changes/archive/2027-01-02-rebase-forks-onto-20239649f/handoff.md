# Handoff — rebase-forks-onto-20239649f

**Objective.** Move both Flare forks onto frozen `upstream/main` commits: core `73a95ac8c` (`v0.8.0`) → `20239649faf48170ef5c839b1bd629ae0301f88b` (`20239649f`) and recipes `2bbdfb347` → `4e75c24467607196276eeda635fa3bba7e2cd9ee` (`4e75c2446`), locking FlashInfer `branch = "main"` to `1ee25b642b9a4268d5bba0e871f6cf1a80257bb4` for planned release `v0.8.1-r1`.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Location & Stage

- **Core worktree:** `/home/rjdollete/dev/flare-local-inference.worktrees/rebase-q1uohd` (`wt/rebase-q1uohd` at `076a2e0ef`, matching `deploy` and sibling worktree `tool-bug-fix-41cqpu`).
- **Paired recipes repo:** `/home/rjdollete/dev/hyperflare-recipes` (`deploy` at `93c768819`, `base/current` at `2bbdfb347`; `upstream` already fetched to `4e75c2446`; fresh worktree `wt/rebase-onto-4e75c2446` not yet created).
- **Stage:** Planning complete (Tier 3; `proposal.md`, `design.md` with reconciled `rad-design-reviewer` and `bomb-squad` reviews, `specs/muse-glimmer-serving/spec.md`, and `tasks.md` all clean under `radflow-lint` and `openspec validate`). Zero code files modified; `openspec/changes/rebase-forks-onto-20239649f/` is untracked.

## Environment & Constraints

- **Protobuf compiler:** `protoc` is absent from `PATH` and `~/.cache/elephant-protoc/protoc` is `35.1`; use `PROTOC=~/models/.cache/protoc-36.2/bin/protoc` (verified `libprotoc 36.2`, matches `Protobuf Python Version: 7.36.2`).
- **Live GPU container:** `vllm-console-2026-12-04-vllm-omni-base-gpu1-5060-ti-12gb-cap` is running on GPU 1. Keep Phase 1 strictly CPU-only (< 14 GiB RAM, <= 4 jobs), no container builds, no `gate.sh`, and no GPU use.
- **Worktree & ref boundaries:** `scripts/fork/rebase.sh` refuses `wt/rebase-q1uohd` while it shares `deploy`'s tip; run plain `git rebase --onto` without `--update-refs` or moving `base/current`, `deploy`, `patch/*`, or sibling worktrees until Phase 2 landing approval.
- **Assumed choices still unratified by operator:** retiring `WindowedPatch` (`770757608`, tags `13`/`12`/`13`, breaking retired `v0.7.6-r1`–`v0.7.7-r2` `muse_glimmer_1_5_nvfp4` cores) and unused `modelopt_w4a16_nvfp4_layers` so upstream `#1648` `SlicedCanvas` keeps `13`/`12`/`13`; pausing after Phase 1 before container builds, `gate.sh`, GPU export, or ref moves.

## Resume Prompt

```text
/rad-apply rebase-forks-onto-20239649f

Read openspec/changes/rebase-forks-onto-20239649f/handoff.md first. Working in /home/rjdollete/dev/flare-local-inference.worktrees/rebase-q1uohd (wt/rebase-q1uohd) and paired /home/rjdollete/dev/hyperflare-recipes, recheck git and container state, execute Phase 1 (tasks 1–6: backup tags, two-fork replays with protoc 36.2, adaptations, recipes uv.lock pin, survival sweep, and targeted CPU verification under 14 GiB), and stop at the Phase 2 operator pause before any image build, gate.sh run, GPU use, or moving deploy, base/current, or patch/* refs.
```
