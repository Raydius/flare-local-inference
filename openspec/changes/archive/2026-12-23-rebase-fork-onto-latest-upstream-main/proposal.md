# Rebase both forks onto the latest upstream/main and prepare the next fork revision

Tier: 3
Type: feature

## Stated Requirements

- "Pull the last upstream/main and help me rebase the fork"

## Why

The fork's base `d4d904ed8` is 18 core commits and 15 recipes commits behind the fetched `upstream/main` tips (`706fdae0f`, `92d9f7f3f`), which add multi-host rendezvous authentication, HTTP/2 and admission hardening, persisting L2 VRAM eviction, a `PreparedWeightCatalog` rebuild command, and SM80/SM86 preparation. The 239-commit core stack and 126-commit recipes stack sit on the stale base, so every local build lacks that work.

## What Changes

- Fetch both upstreams, freeze each target by commit (never the moving `upstream/main`), back up `deploy`, every `patch/NN` branch and `base/current`, and replay both stacks on `wt/` branches per `FORK.md` "Moving to a newer upstream" steps 1–9.
- Record the upstream baseline at the frozen targets only, resolve conflicts to both sides on upstream's structure with a conflict log, and regenerate `runtime_core_pb2.py` with protoc 36.2 where the proto changes.
- Gate the replayed pair in a preparation image built from the replayed commits; the gate must add no failing test id to the baseline.
- Give every active patch in `README.md` a kept / adapted / retired verdict on the new base, with a failing probe on unpatched upstream for kept or adapted verdicts (step 10).
- Build the release image from the gated commits and hand its tag to the operator (step 11); record the move in `base/current`, the backup tags, `README.md` and `docs/TODO.md` (step 12).
- After the operator reports that the exported cores serve, and outside this change's tasks: move `deploy` and tag the release in both forks.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- none: the move changes no requirement; `fork-base-move` and `release-versioning` govern it as written (`skip_specs: true`).

## Impact

- Core fork `Raydius/flare-local-inference` and recipes fork `~/dev/hyperflare-recipes`: new `wt/rebase-fork-onto-latest-upstream-main` branches; `deploy` moves only after the operator's served report.
- `~/LocalApps/vllm-env/build/flare-ignition/`: `build.sh` gate and release images from the two replayed commits; FlashInfer pin selected after the replay, `uv.lock` written once at the top.
- Docker: two `local/flare-ignition` image builds (gate and release) and CPU-only test containers capped at 14 GiB; no GPU use, no export started by the agent.

## Blast Radius

1. grepped `git rev-list --count base/current..deploy` — 239 fork commits in core on `d4d904ed8`; recipes `git -C ~/dev/hyperflare-recipes rev-list --count base/current..deploy` — 126.
2. grepped `git rev-list --count base/current..upstream/main` — 18 upstream core commits to `706fdae0f` (`v0.7.9-15-g706fdae0f`); recipes `git rev-list --count base/current..upstream/main` — 15 to `92d9f7f3f`. Both targets are the fetched tips as of 2026-12-22; the apply re-fetches and freezes them by commit.
3. grepped `git diff -M --name-status base/current upstream/main` — one rename, `ignition/preparation/queued_upload_sm89.ptx` → `queued_upload.ptx` (99%, in `706fdae0f`), and no deleted tree; no upstream commit in the range moves directories into the recipes repository, so FORK.md step 4's split replay does not apply. Verify at apply: re-run this search on the frozen range before replaying.
4. grepped the intersection of `git diff --name-only base/current deploy` and `base/current upstream/main` — 47 paths, including `helios/proto/runtime_core.proto`, `helios/src/frontend/images/{conditioned,mod,packing,patch_merge,patches}.rs`, `flare-cli/src/{cli,main}.rs`, `heliopause/src/export/binding.rs` and `README.md`.
5. helios/proto/runtime_core.proto:542 — upstream `706fdae0f` declares `enum ImagePreparationKind`; the fork's `MUSE_GLIMMER_IMAGE_PREPARATION = 11` number and the free-field check must be re-confirmed against the frozen proto at apply, and `runtime_core_pb2.py` regenerated with protoc 36.2, never hand-merged.
6. grepped `git show upstream/main:pyproject.toml` — upstream floats FlashInfer on `local-inference-lab/flashinfer` `branch = "main"`; the fork's pin and `uv.lock` are selected and written once at the top after the replay, per FORK.md step 7.
7. `FORK.md:132` — `deploy` moves only after the gates pass; `FORK.md:167` — `scripts/fork/rebase.sh <commit>` runs from a copy outside the worktree with `STACK_TIP` set to the `wt/` branch; `scripts/fork/rebase.sh` refuses a tip coincident with another branch, so the `wt/` branch must sit strictly above `deploy`'s commit or its `git rebase --onto` fallback runs directly.
8. `README.md:44` — Active patches table to judge at step 10; `openspec/lessons.md` consulted: `a-base-move-is-proven-by-a-served-export` (served export precedes release) and `judge-a-patch-against-what-upstream-added-not-what-it-lacks` (verdicts against upstream enumerations, not absence).
