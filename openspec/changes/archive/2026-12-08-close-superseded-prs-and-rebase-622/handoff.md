# Handoff — close-superseded-prs-and-rebase-622

**Objective:** Close superseded PRs `flashinfer#67` and `hyperflare-recipes#119`, then rebase `NVIDIA/hyperflare-inference#622` (`pr/persisting-l2-bound`) onto current `upstream/main`.
**Location:** `/home/rjdollete/dev/flare-local-inference.worktrees/pr-audit-k79j2e` (`wt/pr-audit-k79j2e`; `openspec/changes/close-superseded-prs-and-rebase-622/`).

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Stage and stopping point

- **Stage:** Planning complete (`4/4` artifacts pass `radflow-lint` and `openspec validate --strict`); `0/7` tasks checked in `tasks.md`.
- **Git state:** Only untracked `openspec/changes/close-superseded-prs-and-rebase-622/` here; no PRs closed, no branches pushed, `../pr-l2-base` and `../pr-l2-bound` not yet updated.
- **Next (`radflow-lint --next`):** `rad-apply` on `close-superseded-prs-and-rebase-622`.

## Essential context

- **Deadline:** `NVIDIA/hyperflare-inference#622` got a 7-day merge-conflict auto-close warning from `flare-autobot` on 2026-12-07 (~2026-12-14).
- **Superseded PRs (`1.1`, `1.2`):** `local-inference-lab/flashinfer#67` landed via `#199` (`886a1a91`). `local-inference-lab/hyperflare-recipes#119` is fixed at `main` `gdn_recovery.py:31-38`; note in the closing comment that `test_gdn_recovery_convolved_prepare_binds_short_conv_jit_kernel` is omitted.
- **Rebase state (`2.1`–`2.5`):** Local `upstream/main` is stale (`de91bf16a`); remote was `60f01cb27` (`docs/design-review.md` digest `f9a4`). Fetch `upstream`, reset existing `../pr-l2-base` and `../pr-l2-bound`, and keep `deploy` and `wt/pr-audit-k79j2e` untouched.
- **Upstream conflicts:** Preserve `#849`'s deferred `stack_limit::STACK_LIMIT_ID` skip in `NativeResources::initialize` (`skip_limit: Some(stack_limit::STACK_LIMIT_ID)`) and cover `#723`'s `codec_context` (4th `apply_context_settings` site).
- **Evidence & scope:** Core `gb202-tp1-202611262358` is not on disk; verify via targeted baseline-vs-branch `runtime_core::` CPU tests and attribute the prior RTX 5060 Ti run to `59adc480f`/`9b20aad30`. Leave optional Autobot nits out (`design.md` `## External Review`).
- **Deferred (not in this change):** `NVIDIA/hyperflare-inference#229` (2026-12-07 7-day auto-close warning + Autobot Round 2 blockers) and `local-inference-lab/hyperflare-recipes#109`.

## Resume prompt

```text
/rad-apply close-superseded-prs-and-rebase-622

Read openspec/changes/close-superseded-prs-and-rebase-622/handoff.md first. Work in /home/rjdollete/dev/flare-local-inference.worktrees/pr-audit-k79j2e, recheck git and PR state before acting, then run the task graph: close flashinfer#67 and hyperflare-recipes#119 first (tasks 1.1–1.2), then fetch upstream/main and rebase, test, re-acknowledge, push, and update NVIDIA/hyperflare-inference#622 (tasks 2.1–2.5).
```
