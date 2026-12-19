# Rebase pr/fix-kv-extend-embedding-double-count (PR #1207) onto latest upstream/main (e6ec8ebc0)

Tier: 1
Type: bug
External Review: Waived — Tier 1 (pure mechanical rebase of single-file PR #1207 onto upstream/main e6ec8ebc0; sole conflict is EOF test block plus two test-only calls updated to upstream's converge_unreplicated helper, with zero production logic changes relative to ac387611c)

## Stated Requirements

- "Help me rebase 1207"
- "Track progress in your native task list: seed it with the propose phase steps (proposal, design, external review, spec deltas, tasks) now and keep step statuses updated as you work."

## Root Cause

missing-edge-case: `upstream/main` advanced past PR #1207's base (`cfc388f6e..e6ec8ebc0`), appending `#1189` and `#1117` unit tests at the end of `helios/src/runtime_core/memory.rs:8890` and adding a `replicated_allocs` parameter to `converge_host_kv_plan` (`helios/src/runtime_core/memory.rs:1825`, wrapped by upstream test helper `converge_unreplicated`), leaving PR #1207 (`ac387611c`) `CONFLICTING` / `DIRTY` on GitHub.

## Blast Radius

1. `helios/src/runtime_core/memory.rs:8617-8890` — sole merge conflict in `git merge-tree --write-tree --merge-base cfc388f6e upstream/main ac387611c` (EOF unit test block collision with `#1189`/`#1117` tests); two test calls to `converge_host_kv_plan` update to upstream's `converge_unreplicated` helper.
2. grepped 'embedding_memory|EmbeddingHostMemory|host_memory(' across `upstream/main:helios/src/` and diffed `docs/design-review.md` (`cfc388f6e..upstream/main`) — all four production hunks auto-merge cleanly, `EmbeddingHostMemory::total()` has no new production callers (still only `used_host_before_async`), `#1147` preserves `resident_bytes` -> `embedding_memory.loaded` semantics while folding `hybrid` into `disk`, and `docs/design-review.md` digest is unchanged (`a8c2`).

## Why

PR `NVIDIA/hyperflare-inference#1207` (`pr/fix-kv-extend-embedding-double-count`, commit `ac387611c`) passed automated review as ready to merge, but subsequent commits on `upstream/main` (`#1189`, `#1147`, `#1117`, tip `e6ec8ebc0`) left it `CONFLICTING` / `DIRTY` on GitHub. Rebasing `pr/fix-kv-extend-embedding-double-count` onto the latest `upstream/main`, keeping all four production hunks intact, resolving the EOF test conflict, adapting the two test calls to `converge_unreplicated`, validating CPU tests on both the rebased branch and a pristine `upstream/main` checkout, and refreshing the commit message and PR description (dropping the pre-`#1147` `hybrid` wording and adding `Signed-off-by`) restores `MERGEABLE` status.

Consulted lessons: `openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr`, `openspec/lessons.md#upstream-moves-mid-replay-refreeze`.

## What Changes

- Fetch latest `upstream/main` and create temporary worktrees for `pr/fix-kv-extend-embedding-double-count` and a pristine `upstream/main` baseline (keeping `openspec/` strictly out of the upstream PR branch).
- Rebase `pr/fix-kv-extend-embedding-double-count` onto `upstream/main`, keeping both upstream's `#1189`/`#1117` tests and PR #1207's three `post_embedding_host_budget_*` tests in `helios/src/runtime_core/memory.rs` and updating the two test `converge_host_kv_plan` calls to `converge_unreplicated`.
- Run baseline-relative CPU validation (`cargo test --locked --release --features runtime-core,server --lib` for `post_embedding_host_budget`, `deferred_engram_row_cache_policy_and_integrated_budget_equivalence`, `converge_host_kv_plan`, and `runtime_core::`) on both the rebased branch and the pristine `upstream/main` checkout.
- Re-review the staged diff and four-part commit message against `upstream/main:docs/design-review.md` (`a8c2`) and `.agents/skills/repo-prose/SKILL.md`, commit with `Signed-off-by: Ray Dollete <ray@raydollete.com>` and `Design-Signed-Off-By: ...; design-review=a8c2` accepted by `.githooks/commit-msg`, force-push `pr/fix-kv-extend-embedding-double-count` to `origin`, update PR #1207's description with the new base SHA and evidence, and remove the temporary worktrees.
