# Handoff — rebase-forks-onto-dda6df0fe

**Objective:** Move both forks (`~/dev/flare-local-inference` and `~/dev/hyperflare-recipes`) onto pinned `upstream/main` commits (`dda6df0fe` / `2bbdfb347`) and FlashInfer `main` (`43299d52f`), executing Phase 1 (backup tags, staged replay, `replay_check` equivalents, `uv.lock`, targeted CPU tests) and pausing before any image build, container gate, GPU use, or branch move.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Location & Stage

- **Core worktree:** `/home/rjdollete/dev/flare-local-inference.worktrees/rebase-bujite` (branch `wt/rebase-bujite`, currently at `deploy` `a3d8bfbbb`; untracked `openspec/changes/rebase-forks-onto-dda6df0fe/` only).
- **Recipes repo:** `~/dev/hyperflare-recipes` (`deploy` at `533e4d3d4`; create fresh worktree `~/dev/hyperflare-recipes.worktrees/rebase-onto-2bbdfb347` on `wt/rebase-onto-2bbdfb347` in Task 1; leave `wt/rebase-fork-onto-latest-upstream-main` untouched).
- **Stage:** Planning complete (`proposal.md`, `design.md`, `tasks.md`, `skip_specs: true`; `radflow-lint` and `openspec validate --strict` clean). Zero tasks executed yet.

## Pinned Targets & Critical Constraints

- **Core:** `706fdae0f` → `dda6df0fed2950c031827e9f335484ab7749507a` (`dda6df0fe`).
- **Recipes:** `92d9f7f3f` → `2bbdfb347d726d26f37083049ef38ed71ca7cbae` (`2bbdfb347`). Drop PR #689 (`44368e548`) and PR #654's 1M-context hunk only; keep upstream `muse_glimmer/bootstrap.py` `context: int = 1_048_576`, fork `kv_cache_dtype="bf16"`, and `DraftModelParameters`.
- **FlashInfer:** `43299d52f8bec6d0108bcc5dc55f3fd8ce1f4b0d` (`branch = "main"` in `pyproject.toml`, exact SHA in `uv.lock`).
- **Version:** `v0.7.11-r1` (tag only after Phase 2 served checks and operator landing approval).
- **Live GPU boundary:** Muse Glimmer 1.5 is being served on this host. Do NOT touch containers, build images, use the GPU, or run full suites / `gate.sh` in Phase 1; keep CPU commands < 14 GiB and stop only PIDs you started.
- **Rebase traps:** Use plain `git rebase --onto` (NO `--update-refs`, NO `git tag -f base/current`) in Phase 1 so `deploy`, `base/current`, `patch/*`, and sibling `wt/*` stay unmoved. Regenerate `runtime_core_pb2.py` with `~/models/.cache/protoc-36.2/bin/protoc` (`libprotoc 36.2`), NOT `~/.cache/elephant-protoc/protoc` (`35.1`).
- **Landing:** Phase 2 lands via `FORK.md` step 11 (`--force-with-lease`), never `/rad-close` fast-forward merge.

## Resume Prompt

```text
/rad-apply rebase-forks-onto-dda6df0fe

Read openspec/changes/rebase-forks-onto-dda6df0fe/handoff.md first, then proposal.md (## Stated Requirements) before any other action. Work in /home/rjdollete/dev/flare-local-inference.worktrees/rebase-bujite and execute Phase 1 tasks only (backup tags, staged worktree replays without --update-refs, protoc 36.2 regeneration, silent-merge fixes, fork_line_survival + Helios test compile, recipes uv.lock, and targeted CPU tests < 14 GiB). Stop at the Phase 2 operator pause before any container, image build, full gate, GPU use, or branch/tag move.
```
