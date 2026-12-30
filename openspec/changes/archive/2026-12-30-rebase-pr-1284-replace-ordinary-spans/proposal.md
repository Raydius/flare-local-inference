# Rebase and refresh PR #1284 onto upstream/main

Tier: 2
Type: bug

## Stated Requirements

- "What is the current state of PR 1284?"
- "Rebase and refresh"

## Root Cause

missing-edge-case: On `upstream/main`, `replace` is omitted from `filter`'s `exact` set (`helios/src/frontend/jinja/vm.rs:942`), causing `ordinary_result` to mark the entire rendered string ordinary whenever a template applies `| replace(...)` or `.replace(...)` to a mixed template-control and request string; meanwhile `upstream/main` (`651d2b764..056864d7b`) merged `#1531` (`52cdf5ce7`, adding `"int"` to `filter`'s `exact` set and appending tests) and `#1571` (`668b9c247`, modifying `vm.rs` and appending tests), leaving PR #1284 (`bcc4a59c0`) conflicting in `helios/src/frontend/jinja/vm.rs` and `helios/src/frontend/jinja/tests.rs`, carrying two unrelated stale-base CI failures, and using pre-policy commit headers/trailers without `Audit-Attestation:` or `tree=<4-hex>`.

## Blast Radius

1. `helios/src/frontend/jinja/value.rs:28` — carry PR #1284's `Notes::push_ordinary` and `Value::append_text_and_ordinary` (`helios/src/frontend/jinja/value.rs:187`) cleanly onto `upstream/main` without disturbing `#1531`'s `contains_key`, `write_repr`, and `equals` additions.
2. `helios/src/frontend/jinja/vm.rs:942` — resolve the conflict in `filter()`'s `exact` set by keeping both upstream `#1531`'s `| "int"` and PR #1284's string-receiver, non-ordinary-`from` `"replace"` clause, while carrying `filter_value`'s single-pass `replace` span propagation (`helios/src/frontend/jinja/vm.rs:1002`) and `method()`'s string `.replace(...)` delegation (`helios/src/frontend/jinja/vm.rs:1287`) cleanly alongside `#1571`'s `SortKey` changes.
3. `helios/src/frontend/jinja/tests.rs:705` — keep both `#1531`'s `("{r}|int({m})", true)` and PR #1284's `("{m}|replace('x', 'y')", true)` / `("({m}).replace('x', 'y')", true)` entries in `builtins_keep_provenance_over_mixed_operands` (removing them from `whole`), and append `replace_preserves_ordinary_spans_and_hints` after `#1531`/`#1571`'s appended tests at the end of `tests.rs`.
4. grepped `replace` across `upstream/main:helios/src/frontend/jinja/` and queried open PRs on `NVIDIA/hyperflare-inference` (`jinja`) — no other landed upstream commit or active PR fixes `replace` ordinary-span provenance (stale open PR `#1103` overlaps the file textually without fixing `replace` provenance); `README.md:90` already tracks PR #1284 on `deploy` and needs no fork code changes.

## Why

Upstream pull request `NVIDIA/hyperflare-inference#1284` (`pr/helios-jinja-replace-ordinary-spans`, head `bcc4a59c0`, base `651d2b764`) received `flare-autobot`'s Ready To Merge verdict on 2026-12-21, but is now `CONFLICTING` against `upstream/main` (`056864d7b`) due to `#1531` and `#1571`, shows two unrelated stale-base CI failures (`spin_wait_until` and Windows `parity_keys_parse_and_validate`), and carries older commit headers/trailers that no longer pass upstream's `.githooks/commit-msg` and push rules. Rebasing PR #1284 cleanly onto live `upstream/main`, verifying with unpatched baseline-relative CPU tests (including prepared template fixtures if runnable), squashing/re-committing with freshly audited four-part headers and personal attestation trailers, and refreshing the PR description restores clean mergeability and CI signal.

Consulted lessons: `openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr`, `openspec/lessons.md#judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `openspec/lessons.md#upstream-moves-mid-replay-refreeze`.

## What Changes

- Fetch latest `upstream/main`, confirm live tip and that no newly landed commit supersedes PR #1284, and rebase sibling worktree `/home/rjdollete/dev/flare-local-inference.worktrees/pr-helios-jinja-replace-ordinary-spans` (`pr/helios-jinja-replace-ordinary-spans`) onto live `upstream/main`, keeping `openspec/` strictly absent from the PR branch.
- Preserve PR #1284's exact `bcc4a59c0` behavior across `helios/src/frontend/jinja/value.rs`, `helios/src/frontend/jinja/vm.rs`, and `helios/src/frontend/jinja/tests.rs` while retaining all upstream `#1423`, `#1531`, `#1618`, and `#1571` changes cleanly.
- Run unpatched baseline-relative CPU release tests (`frontend::jinja` unit tests, plus `FLARE_TEST_TEMPLATE_DIR` prepared template fixtures if `tests/frontend/prepare_templates.py` succeeds offline/online without error, and `helios` `frontend::tests`) on both the rebased PR worktree and a temporary pristine `upstream/main` baseline worktree, reporting any skipped/unrun checks honestly.
- Read `upstream/main`'s `docs/design-review.md`, `AGENTS.md`, `.githooks/commit-msg`, and `.agents/skills/repo-prose/SKILL.md` in the PR worktree, personally audit the entire staged diff from scratch, commit one clean commit accepted by `.githooks/commit-msg` (ordered four-part headings, freshly computed personal agent attestation and sign-off trailers, and `Signed-off-by: Ray Dollete <ray@raydollete.com>`), force-push `pr/helios-jinja-replace-ordinary-spans` to `origin`, refresh PR #1284's description (updated base SHA, unpatched evidence, `Discord: djRadRacer`), post a concise rebase update comment tagging `@flare-autobot`, and remove any temporary baseline worktree and target dir.

## Capabilities

### New Capabilities

### Modified Capabilities

<!-- No spec-level capability requirements change: `openspec/specs/upstream-contribution-branch/spec.md` already specifies live-main checks, rebase re-attestation, baseline-relative CPU validation, and source-attributed evidence, and `deploy` already carries the replace-span fix. Declared via `skip_specs: true` in `.openspec.yaml`. -->

## Impact

- Upstream PR branch `pr/helios-jinja-replace-ordinary-spans` (`NVIDIA/hyperflare-inference#1284`): 3 private Jinja frontend files (`helios/src/frontend/jinja/{value.rs,vm.rs,tests.rs}`); zero public API, Protobuf, core-format, scheduler, or CUDA-graph changes.
- Local fork branch `deploy`: unchanged (already carries the replace-span fix from `59e3016cd`).
