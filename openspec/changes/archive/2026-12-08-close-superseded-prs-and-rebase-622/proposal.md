# Close superseded PRs #67 and #119 and rebase PR #622 onto upstream main

Tier: 2
Type: bug

## Stated Requirements

- "Close superseded #67 and #119 first, then rebase #622"

## Why

Two open PRs in sibling repositories are already superseded on their upstream `main` branches (`local-inference-lab/flashinfer#67` landed via `#199` at `886a1a91`, and `local-inference-lab/hyperflare-recipes#119`'s `short_conv` getter fix is already on `main` at `hyperflare_recipes/components/gdn_recovery.py:31-37`), and `NVIDIA/hyperflare-inference#622` (`pr/persisting-l2-bound`, rated Ready To Merge by `flare-autobot`) is conflicting with `upstream/main` and faces a 7-day auto-close deadline from `flare-autobot`'s 2026-12-07 notice.

## What Changes

- Close `local-inference-lab/flashinfer#67` on GitHub with a comment citing landing PR `#199` (`886a1a91`).
- Close `local-inference-lab/hyperflare-recipes#119` on GitHub with a comment citing `main`'s `gdn_recovery.py:31-37` fix (`isinstance(..., triton.runtime.JITFunction)` fallback).
- Fetch `NVIDIA/hyperflare-inference` `main` (`60f01cb27` or current tip), update the `pr-l2-bound` (`pr/persisting-l2-bound`) and pristine `pr-l2-base` worktrees to that tip, and rebase PR `#622` onto it as one clean commit preserving upstream's deferred `STACK_LIMIT_ID` handling (`#849`) and covering all four `apply_context_settings` sites including `codec_context` (`#723`).
- Re-review the rebased commit against upstream `main`'s updated `docs/design-review.md` (`f9a4`) and `.agents/skills/repo-prose/SKILL.md`, run baseline-vs-branch Helios CPU tests across both worktrees, push `pr/persisting-l2-bound`, and update PR `#622`'s description and comment attributing the earlier RTX 5060 Ti hardware run to `59adc480f` / `9b20aad30`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `upstream-contribution-branch`: adds a requirement that a superseded upstream PR is verified against upstream `main` before closing, citing the landing commit or code and disclosing any omitted test.

## Impact

- GitHub PRs: closes `local-inference-lab/flashinfer#67` and `local-inference-lab/hyperflare-recipes#119`; force-pushes `Raydius:pr/persisting-l2-bound` and updates `NVIDIA/hyperflare-inference#622`.
- Worktrees: updates existing worktrees `pr-l2-bound` and `pr-l2-base` to current `upstream/main`; leaves the fork `deploy` and `wt/pr-audit-k79j2e` trees untouched beyond this change's planning artifacts.
- Hardware: CPU-only verification (`cargo test --locked --release` on `helios`); GPU 0 and GPU 1 are not touched.

## Root Cause

missing-edge-case: Upstream `NVIDIA/hyperflare-inference` still replays `CU_LIMIT_PERSISTING_L2_CACHE_SIZE` unclamped (`helios/src/runtime_core/mod.rs:116` on fork; upstream `main` lacks any bound), while upstream `#723` (codec green context) and `#849` (deferred ELF64 `STACK_LIMIT_ID` sizing) modified the same limit loops and `docs/runtime-core-design.md`, causing merge conflicts on `pr/persisting-l2-bound` (`9b20aad30`).

## Blast Radius

1. helios/src/runtime_core/mod.rs:116 — `apply_context_limits`, the persisting L2 clamping helper carried by PR `#622` (must preserve upstream `#849`'s `STACK_LIMIT_ID` skip on non-primary `initialize`)
2. helios/src/runtime_core/mod.rs:137 — `apply_driver_context_limits`, the CUDA driver wrapper queried lazily for `CU_DEVICE_ATTRIBUTE_MAX_PERSISTING_L2_CACHE_SIZE`
3. helios/src/runtime_core/mod.rs:724 — `NativeResources::initialize` non-primary context limit loop (upstream `#849` skips `stack_limit::STACK_LIMIT_ID` here)
4. helios/src/runtime_core/mod.rs:1070 — `NativeResources::prepare_kernels` primary, worker, compute, and codec green-context `apply_context_settings` call sites (upstream `#723` added `codec_context`)
5. helios/src/runtime_core/mod.rs:2372 — `apply_context_settings`, updated to pass `device` into `apply_driver_context_limits`
6. helios/src/runtime_core/mod.rs:2734 — `persisting_l2_limit_tests`, CPU unit tests for clamping, non-L2 pass-through, and lazy device-attribute reads
7. docs/runtime-core-design.md:317 — `NativeResources::load` rebuild-order summary stating the persisting L2 cache bound (relocated by upstream `#843` / `#849`)
8. grepped `context_limit` across `NVIDIA/hyperflare-inference` `main:helios/src` — only `helios/src/runtime_core/mod.rs` calls `cuCtxSetLimit`; `memory.rs` uses `context_limit` for `max_sequence_tokens` and `persistent_worker.rs` only calls `query_context_limit` in tests
9. openspec/lessons.md:66 — `judge-a-patch-against-what-upstream-added-not-what-it-lacks` consulted: audited upstream `#849` (`STACK_LIMIT_ID` deferral) and `#723` (`codec_context`) on `main`
10. openspec/lessons.md:82 — `read-upstreams-contribution-rules-before-planning-a-pr` consulted: checked upstream `docs/design-review.md` (`f9a4`), `AGENTS.md` PR four-part order and `Discord:` line, and dropped unrequested edits
