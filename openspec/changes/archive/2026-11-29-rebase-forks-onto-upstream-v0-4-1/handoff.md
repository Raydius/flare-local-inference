# Handoff — rebase-forks-onto-upstream-v0-4-1

Move the core and recipes forks onto upstream past `v0.4.1` (core `9375d679`, recipes `72498d4a`, FlashInfer `335459b2`; retargeted from `a54a8b8a`/`013a3bb0`/`0ddf1a46` on the operator's "Retarget to tips") and release both as `v0.4.1-r1`.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Stopping point

Stage: all 20 tasks are ticked; rad-simplify found nothing to change; rad-verify wrote PASS-WITH-FINDINGS (`verification.md`), fixing two medium findings: recipes 2d77785b (Elephant-1 declares `--prompt-logprobs` again) and vllm-env 04c03b1 (the editor re-probes only for recipes whose flags were read). Next: rad-sync, rad-archive, rad-close.

- Core `wt/rebase-forks-onto-upstream-v0-4-1` at 8bbcec10 (worktree `~/dev/flare-local-inference.worktrees/rebase-0-4-1-cd633e`); the images were built from 5a0d213b, and 8bbcec10 changes only `README.md`, `FORK.md` and `docs/TODO.md`.
- Recipes `wt/rebase-forks-onto-upstream-v0-4-1` at 2d77785b (the 0.4.1-r1 preparation image predates it: it has bc632324, so it refuses `--prompt-logprobs` for Elephant-1) (worktree `~/dev/hyperflare-recipes.worktrees/rebase-forks-onto-upstream-v0-4-1`); its `uv.lock` names core 5a0d213b and FlashInfer d0301ec6.
- Console: `~/LocalApps/vllm-env` main is fast-forwarded to 04c03b1 (commits e3221d6, 420e583 and 04c03b1 of branch `wt/rebase-forks-onto-upstream-v0-4-1`), with the other change's (`fix-flare-package-fingerprint-invalidation`) uncommitted edits re-applied; `console/launchers/docker.py` was merged by hand onto that change's `flare_export_argv` structure. The `localai` service was restarted on that code.
- Images: serving `local/hyperflare-inference:0.4.1-r1` (image id f8cccbab, prints `flare 0.4.1-r1`); preparation `local/flare-ignition:0.4.1-r1` = `5a0d213b-bc632324` (image id 40374b1f).
- GPU 0 serves "2026-11-28 Flare v0.4.1-r1 YaRN config" (package `gb202-tp1-202611290811`).
- Pushed: only FlashInfer `evict-planned-jits-335459b2` (d0301ec6). Core, recipes and console commits are local.

## Landing steps still open (operator-gated)

- Relock the recipes fork to the final core commit before tagging: FORK.md's pairing rule wants the recipes tag to lock the core tag's commit (now 8bbcec10, docs-only past 5a0d213b); `build.sh` refuses a mismatch.
- Delete the retired `patch/06` and `patch/07` branches (local and remote) when `deploy` moves; backups are `backup/pre-rebase-20261128-*` tags.
- Push both forks' branches, move `deploy`, tag `v0.4.1-r1` in both.
- The Elephant-1 copy's `--gpus` row was set to `device=0` for the window; the source profile serves on GPU 1.
- The two "2026-11-27 PR212 …" console profiles (unforked upstream image `3c73cd1d-ec62b550`) are now refused for `--mtp-draft-tokens` and the speculative method, which earlier launches dropped silently.

## Operator decisions

- CPU baselines and gates run in CPU-only `local/flare-ignition` containers (2026-11-28).
- Task 8.1 keeps the DaisyRose migration note (2026-11-28).
- Task 6.1 in a separate vllm-env worktree (2026-11-28); FlashInfer branch pushed (2026-11-28).
- The 13 FlashInfer GPU test failures are recorded as upstream test defects (2026-11-28).
- Console change merged into main now, around the other change's uncommitted edits, then the console restarted (2026-11-28).
- GPU 0 window granted once; the draft-folder manifest defect fixed by recording the folder by name, GPU 0 idle meanwhile (2026-11-28).
- "Drive this with common sense" while the operator is away (2026-11-29).

## Resume prompt

```
/rad-sync rebase-forks-onto-upstream-v0-4-1
Read openspec/changes/rebase-forks-onto-upstream-v0-4-1/handoff.md first. rad-verify passed with findings (both fixed); continue with rad-sync, then rad-archive. Push nothing without the operator's go.
```
