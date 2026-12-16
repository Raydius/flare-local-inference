# Rebase pr/muse-glimmer (PR #229) onto latest upstream/main (80efef5b)

Tier: 1
Type: bug
External Review: Waived — Tier 1 (pure mechanical rebase onto upstream/main 80efef5b with single generated-file conflict in runtime_core_pb2.py; zero Rust or Python logic changes relative to SM120-verified fe137a2f)

## Stated Requirements

- "Pull the latest upstream/main and then rebase pr/muse-glimmer onto it."
- "Track progress in your native task list: seed it with the propose phase steps (proposal, design, external review, spec deltas, tasks) now and keep step statuses updated as you work."

## Root Cause

missing-edge-case: `upstream/main` advanced 35 commits past PR #229's base (`c9c0c364..80efef5b`), adding `GrammarDelivery` (`#1008`) and video NVENC enums (`#1019`) to `helios/proto/runtime_core.proto` and regenerating `ignition/preparation/runtime_core_pb2.py:1-25` with `protoc 7.36.2`, causing a merge conflict in `ignition/preparation/runtime_core_pb2.py` (`CONFLICTING` / `DIRTY` on GitHub) while `@flare-autobot` declined re-review of `fe137a2f` until a new commit is pushed.

## Blast Radius

1. `ignition/preparation/runtime_core_pb2.py:1-25` — the sole merge conflict on `git merge-tree --write-tree --name-only upstream/main fe137a2f` in `/home/rjdollete/models/.cache/glimmer-split/core`; regenerate cleanly from the auto-merged `helios/proto/runtime_core.proto` using `/home/rjdollete/models/.cache/protoc-36.2/bin/protoc` (`Protobuf Python Version: 7.36.2`), which also clears the `7.36.1` vs `7.36.2` generator nit.
2. grepped 'WINDOWED_PATCH|WINDOWED_IMAGE_LAYOUT|AREA_BUDGET' across helios/proto/runtime_core.proto (and checked `git merge-tree --write-tree --name-only upstream/main fe137a2f`) — only `ignition/preparation/runtime_core_pb2.py` conflicts; all 29 non-generated files auto-merge cleanly with zero wire-tag collisions and no further sites affected.

## Why

After completing live SM120 GPU export, serving, pre-PR `Qwen` core replay, and `FLAREIMG\x01` disk cache replay on `fe137a2f`, `@flare-autobot` declined to re-review without a newly pushed commit and `upstream/main` (`80efef5b`) introduced a single generated-file conflict in `ignition/preparation/runtime_core_pb2.py`. Rebasing `pr/muse-glimmer` onto `upstream/main` (`80efef5b`) without altering any Rust or Python logic restores `MERGEABLE` / `CLEAN` status, updates `Design-Signed-Off-By` to `80efef5b`'s `docs/design-review.md` digest (`9daef45c`), triggers `@flare-autobot` re-review on the new commit, and preserves today's SM120 GPU verification evidence.

Consulted lessons: `openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr`, `openspec/lessons.md#upstream-moves-mid-replay-refreeze`.

## What Changes

- Fetch latest `upstream/main` in `/home/rjdollete/models/.cache/glimmer-split/core` (currently `80efef5bd`) and sync `/home/rjdollete/models/.cache/glimmer-split/core-base` to the exact same base commit.
- Rebase `pr/muse-glimmer` onto that fetched `upstream/main` commit, resolving the sole conflict in `ignition/preparation/runtime_core_pb2.py` by regenerating it with `protoc 36.2` (`7.36.2`) while keeping all 29 source files semantically identical to `fe137a2f`.
- Run baseline-relative CPU validation (`helios --features runtime-core,server`, `heliopause` via `openssl-shim`, and targeted `pytest tests/preparation/test_frontend_spec.py tests/preparation/test_core_boundary.py`) against the synced `core-base`, commit with the four-part message including the SM120 evidence and `Design-Signed-Off-By: ...; design-review=9daef45c`, push `pr/muse-glimmer` to `origin`, update PR #229's description with the new base SHA, and ping `@flare-autobot` for re-review.

## Capabilities

### New Capabilities

### Modified Capabilities

## Impact

- Target PR worktree: `/home/rjdollete/models/.cache/glimmer-split/core` (branch `pr/muse-glimmer`, PR `NVIDIA/hyperflare-inference#229`); baseline worktree `/home/rjdollete/models/.cache/glimmer-split/core-base`.
- Wire compatibility: unchanged relative to `fe137a2f` (`WINDOWED_PATCH_IMAGE_PREPARATION = 12`, `ImageSettings.windowed_patch = 12`, `WINDOWED_IMAGE_LAYOUT = 11`, nested `ImageEnvelopeTokens envelope = 4`); `runtime_core_pb2.py` matches `upstream/main`'s `7.36.2` generator version.
