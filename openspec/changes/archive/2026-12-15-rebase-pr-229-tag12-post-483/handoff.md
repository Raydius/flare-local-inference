# Handoff — rebase-pr-229-tag12-post-483

## Objective and location

Rebase upstream PR `NVIDIA/hyperflare-inference#229` (`pr/muse-glimmer`) onto post-`#483` `upstream/main` (`2b4676da`), renumber `WindowedPatch` to wire tag `12` with nested `ImageEnvelopeTokens envelope = 4`, unify with post-`#483` helpers, resolve Frontier Review `SF1`–`SF3` + Nits, verify baseline-relative CPU tests (including `heliopause`), and push PR `#229` (Stage 1).

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

- Planning worktree: `/home/rjdollete/dev/flare-local-inference.worktrees/pr-229-syvbb3` (branch `wt/pr-229-syvbb3`; untracked `openspec/changes/rebase-pr-229-tag12-post-483/`).
- Target PR worktree: `/home/rjdollete/models/.cache/glimmer-split/core` (branch `pr/muse-glimmer` at `a2eb9638`, clean, 1 ahead / 30 behind `upstream/main` `2b4676da`).
- Baseline worktree: `/home/rjdollete/models/.cache/glimmer-split/core-base` (currently `1204b6d1`; sync to target `upstream/main` SHA in Task 1).

## Stage and stopping point

- Lifecycle stage: `rad-propose` complete (`4/4` artifacts exist, `radflow-lint` clean, blind `rad-design-reviewer` feedback reconciled in `design.md`); `rad-apply` not yet started (`0/5` tasks complete).
- External context: Owner Decision Path A (`luke`, 2026-12-13) approved `GraphKind::Vision` (`ImageLayoutKind::Windowed = 11`, `vision_cu_window_seqlens`, `vision_reverse_index`). PR `#483` (`7296b8af`) merged taking tag `11` on `ImagePreparationKind`/`ImageSettings`, and Autobot posted a 7-day conflict auto-close warning on 2026-12-13 (~2026-12-20).

## Essential environment and scope notes

- Recheck `git -C /home/rjdollete/models/.cache/glimmer-split/core fetch upstream main` before Task 1 (`openspec/lessons.md#upstream-moves-mid-replay-refreeze`).
- Tooling paths: `OPENSSL_DIR=/home/rjdollete/models/.cache/glimmer-split/openssl-shim` (enables `heliopause` build/test on this host), cargo target `/home/rjdollete/models/.cache/glimmer-split/cargo-target`, Python venv `/home/rjdollete/models/.cache/glimmer-split/venv-branch/bin/python`, `protoc 36.1`.
- Preserve `docs/design-review.md` digest (`467e`) and `.githooks/commit-msg` on `core`.
- Stage 2 (aligning `local-inference-lab/hyperflare-recipes#109`, live SM120 export/serve + pre-PR image-core and `FLAREIMG\x01` replay) is deferred until GPU 0 (currently containerized `flare` PID `657559`, 96.2 GiB) is freed.

## Resume prompt

```text
/rad-apply rebase-pr-229-tag12-post-483

Read openspec/changes/rebase-pr-229-tag12-post-483/handoff.md first, then recheck git status in /home/rjdollete/models/.cache/glimmer-split/core and fetch upstream/main before starting Task 1 in tasks.md.
```
