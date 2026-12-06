# Move the core and recipe forks onto upstream v0.6.2 and prepare release v0.6.2-r1

Tier: 3
Type: feature

## Stated Requirements

- "Pull the latest upstream for main and help me rebase onto it"
- "While that is going, proceed with the fork rebase"
- "There has been another significant release upstream.  Pull it down and re-evaluate the rebase"
- "Upstream main tip (Recommended)" (2026-12-05, choosing the retarget: core `21a18ffb2`, `v0.6.2` plus one commit; recipes `c986b166`)
- "Retarget to the new tips (Recommended)" (2026-12-05, after upstream moved again during the gate: core `de91bf16a`, recipes `6c89721e`, FlashInfer `d28de1fe`)

Assumed: "the latest upstream" is core `f46a99220`, upstream tag `v0.6.1` and the `upstream/main` tip fetched on 2026-12-04, 62 commits past the fork base `e85019b9`; if upstream moves before task 1.1, the move retargets to the new tip and the artifacts are revised.
Assumed: the recipes fork moves in the same change to upstream recipes `main` `a4f44d5e`, 30 commits past its base `b0022165`.
Assumed: the release is `v0.6.1-r1` in both forks, because `v0.6.1` is the target itself.
Assumed: the move runs `FORK.md` "Moving to a newer upstream" steps 1 to 12 and no other check, and ends at step 11 by handing the release image tag to the operator; the agent starts no export and creates or edits no console profile.
Assumed: Muse Glimmer is ported in this change wherever the new base breaks its recipe interfaces, so it still exports.
Assumed: the FlashInfer pin is re-cut on `3c5c7b14`, the revision core `f46a99220`'s `pyproject.toml` pins (upstream recipes `a4f44d5e` still locks its ancestor `5a8ceed8` against an older core), as branch `evict-planned-jits-3c5c7b14` pushed to `Raydius/flashinfer` before step 9's image is built, or retired if that revision passes the fork's cases.
Assumed: `main` was fast-forwarded and pushed in both forks on 2026-12-04 (core `f46a99220`, recipes `a4f44d5e`) before this change, by `scripts/fork/sync.sh` on the operator's request.
Assumed: after the retarget the release is `v0.6.2-r1` in both forks, because `v0.6.2` (`6de4d169b`) is the newest upstream tag that is an ancestor of `21a18ffb2`; `local/flare-ignition:0.6.1-r1` stays as built and is not handed over as the release.
Assumed: the already-replayed stacks (core `c9196d62d`, recipes `50c961dd`) replay onto the new tips, keeping every resolution and fix of the `v0.6.1` replay, and FORK.md steps 3, 8, 9, 10, 11 and 12 run again at the new targets.
Assumed: FlashInfer follows upstream recipes' lock `01e963d0` (8 commits past `3c5c7b14`), because upstream recipes `c986b166` now overrides core's FlashInfer pin through `override-dependencies`.

## Why

Upstream released `v0.5.1` through `v0.6.1` after the fork's base `e85019b9`, and the recipes repository moved 30 commits with them: KV codec declarations, AsyncTransfer, scheduler admission validation and Qwen3.8 prefill work. The fork's `v0.5.0-r1` images lack all of it.

## What Changes

- Replay both forks onto the frozen targets on `wt/` branches with backup tags, an upstream baseline, a conflict log and the gate, per `FORK.md` steps 1 to 9.
- Port Muse Glimmer's image preparation onto upstream's moved image specs (core `0fca99380`, recipes `50080ae3`) where the replay breaks it.
- Re-cut or retire the FlashInfer pin on `3c5c7b14`, and relock the recipes fork on the final core commit with the image's uv.
- Give every active patch in `README.md` a verdict on the new base (step 10).
- Build the release image `local/flare-ignition:0.6.2-r1` from the gated commits and hand its tag to the operator (step 11).
- Record the move in `base/current`, backup tags, `README.md`'s patch tables and `docs/TODO.md` (step 12).
- After the operator reports that the exported cores serve, and outside this change's tasks: move `deploy` and tag `v0.6.2-r1` in both forks.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- none: the move changes no requirement; `fork-base-move` and `release-versioning` govern it as written (`skip_specs: true`).

## Impact

- Core fork `Raydius/flare-local-inference` and recipes fork `Raydius/hyperflare-recipes`: new `wt/rebase-forks-onto-upstream-v0-6-1` branches; `deploy` moves only after the operator's served report.
- FlashInfer fork `Raydius/flashinfer`: a new pin branch or a retired pin.
- `~/LocalApps/vllm-env/build/flare-ignition/`: `flashinfer-gdn-head-ratio.patch` must still apply to the selected revision.
- Docker: two `local/flare-ignition` image builds (gate and release) and CPU-only test containers capped at 14 GiB; no GPU use.

## Blast Radius

1. grepped `git rev-list --count base/current..deploy` — 177 fork commits in core on `e85019b9`; recipes `git rev-list --count b0022165..deploy` — 99.
2. grepped `git log e85019b9..f46a99220` — 62 upstream commits; tags `v0.5.1` to `v0.6.1` lie in the range and `f46a99220` is `v0.6.1`.
3. grepped `git log b0022165..upstream/main` in the recipes clone — 30 commits to `a4f44d5e`, eight of them FlashInfer lock bumps ending at `5a8ceed8` (`3e90bb53`); in `~/dev/flashinfer`, `5a8ceed8` is an ancestor of core's pin `3c5c7b14` (#221, the RoCE send-order half of core `3222a51fc`).
4. grepped `git diff -M --name-status --diff-filter=RD e85019b9 f46a99220` — no renamed or deleted path in core, so step 4's split replay does not apply; recipes deletes only `hyperflare_recipes/recipes/glm53/kda_recovery.py`.
5. grepped the intersection of `git diff --name-only e85019b9 deploy` and `e85019b9 f46a99220` — 44 paths, 21 under `helios/src` (`scheduler.rs`, `model/contract.rs`, `runtime_core/{mod,protobuf,describe}.rs`, `server/runtime.rs`), 7 under `ignition/` (`preparation/frontend.py`, `preparation/rebuild_manifest.py`, `preparation/runtime_core_pb2.py`, `registry.py`, `cli/__init__.py`, `cli/serve.py`).
6. grepped the same intersection in the recipes fork — 28 paths: 9 under `recipes/qwen38/`, `qwen38_dense/{bootstrap,contract}.py`, `muse_spark/contract.py`, `components/{dflash2,gated_delta,gdn_recovery,parallel_draft,causal_draft,paged_batch,linear,weights}.py`, `parameters.py`, `pyproject.toml`, `uv.lock`.
7. grepped `git diff --stat b0022165 upstream/main -- recipes/qwen38 components/dflash2.py components/gated_delta.py` — 27 files, +3,558/−629 (#154 Qwen hybrid geometry, #155 Qwen38 prefill), the code the fork's DFlash2 and Elephant-1 commits change.
8. helios/proto/runtime_core.proto:487 (`deploy`) — the fork's `MUSE_GLIMMER_IMAGE_PREPARATION = 11`; upstream `f46a99220` stops `ImagePreparationKind` at 10, `ImageSettings.profile` at 10 and `FrontendContract` at 10, so fork numbers 11 stay free; upstream adds `TAGGED_JSON = 9`, `BF16 = 3`, `IDENTITY = 3` and `AsyncTransfer` fields 1–10.
9. grepped `git show --stat 0fca99380` — upstream moves image specs to recipes through `ignition/preparation/frontend.py` (+279/−148) and `ignition/registry.py`; recipes `50080ae3` migrates `ImageProcessorSpec`; the fork's Glimmer image preparation changes `frontend.py`.
10. pyproject.toml:47 — the fork pins `Raydius/flashinfer@15153084`, as recipes `deploy:pyproject.toml:32` does; upstream `f46a99220` changes this line to `local-inference-lab/flashinfer` `rev = 3c5c7b14` (grepped `git diff e85019b9 f46a99220 -- pyproject.toml`).
11. grepped `git diff --stat e85019b9 f46a99220 -- docs/design-review.md .githooks` — unchanged, so the `design-review=` digest carries over.
12. grepped `git diff --stat e85019b9 f46a99220 -- ignition/cli ignition/parameters.py` — 5 files, +68/−15 (`cli/config.py` +40); the flag-inventory requirement of `fork-base-move` applies only if these change how flags reach Ignition.
13. README.md:44 — 15 active patch entries to judge, including the FlashInfer pin and `flashinfer-gdn-head-ratio.patch`.
14. docs/TODO.md:19 — the `v0.5.0-r1` exports entry stays open until the operator's served report on `v0.6.1-r1` supersedes it.
15. flare-cli/src/cli.rs:874 — in the 44 shared paths (grepped `LC_ALL=C comm -12`), with `main.rs` (`--generation-defaults`, `--max-context-tokens`), `.github/workflows/release.yml`, both Cargo locks, `ignition/preparation/{aot,contract}.py` and `helios/src/model.rs`; recipes `deploy:hyperflare_recipes/recipes/muse_glimmer_nvfp4/frontend.py:28` passes `image_profile=`, which `f46a99220:ignition/preparation/frontend.py:263` no longer accepts.
16. grepped `git diff --stat e85019b9b f46a99220 -- docs/TODO.txt` — upstream adds 40 lines to the file the fork renamed to `docs/TODO.md`.
17. grepped `git merge-base --is-ancestor adb09a827 3c5c7b14` in `~/dev/flashinfer` — FlashInfer #215's 2:1 Gated DeltaNet head ratio is in `F` and not in `e34540cc`.
18. grepped `git merge-tree --write-tree --merge-base=f46a99220 upstream/main c9196d62d` — core conflicts only in `docs/TODO.txt` (the fork's rename) and `ignition/preparation/runtime_core_pb2.py`; upstream adds `FP8_E4M3_GLOBAL = 4` to an engram `Encoding` enum, no fork number.
19. grepped the same merge in recipes (`--merge-base=a4f44d5e upstream/main 50c961dd`) — conflicts in `recipes/qwen38/{bootstrap,decoder,recipe}.py`, `tests/cli/test_{models,planning}.py`, `tests/preparation/test_frontend_metadata.py` and `uv.lock`; `c371dda8` (#158) packs qwen38 row-shard AllGathers and overlaps the replicated shared expert, the code the steering sidecar and DFlash2 changes touch.
20. grepped `git show c986b166:pyproject.toml` — `override-dependencies = ["flashinfer-python[b12x]"]` with FlashInfer `branch = "main"`, locked at `01e963d0`.

Lessons consulted: `openspec/lessons.md` entries `a-base-move-is-proven-by-a-served-export`, `judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `check-upstream-for-the-fix-before-writing-it` and `a-rebase-tests-only-the-target-the-owner-named`.
