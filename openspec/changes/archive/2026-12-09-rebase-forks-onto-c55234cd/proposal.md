# Move the core and recipe forks onto upstream 86018cf1 and prepare release v0.7.3-r1

Tier: 3
Type: feature

## Stated Requirements

- "Rebase the fork onto c55234cd"

Assumed: the core fork's `deploy` replays onto upstream `86018cf1` (the `upstream/main` tip of 2026-12-09 — the `v0.7.3` release plus its `#803` follow-up; the owner named `c55234cd` when this was proposed and directed the latest upstream on 2026-12-09 after v0.7.3 shipped, and task 1.1's move-ahead rule re-froze twice: to `026d20da`, then to `86018cf1`), and the recipes fork moves in the same move to the last upstream recipes commit dated before it, `8ce927aa` (2026-12-09T23:22:14Z; supersedes `b4d815a7` and `e546475b` under the same rule).
Assumed: `deploy` moves and `v0.7.3-r1` is tagged in both forks only after the gate passes and the operator reports that the exported cores serve; the agent starts no export and creates or edits no console profile.
Assumed: the FlashInfer pin moves to upstream's `de3a55e7`, and the persisting-L2 patch retires because upstream merged PR #622 as `e12eb2a5`; the stack carries no FlashInfer change of its own, so a failing fork case stops the move and reports rather than a pin branch being cut.
Assumed: the release is `v0.7.3-r1` in both forks, because `v0.7.3` is the newest upstream core release tag that is an ancestor of `86018cf1` (`git tag --list 'v*' --merged 86018cf1`, 2026-12-09).
Assumed: the move changes no requirement, so `fork-base-move` and `release-versioning` govern it as written and this change carries no spec delta.

## Why

Upstream moved 108 commits past the fork's base `de91bf16`, carrying tags `v0.7.0` through `v0.7.3`. The range changes the runtime and preparation code the fork patches: scheduler and admission (#715, #844, #863), unified resident/offload cores and graph catalogs (#782), cooperative-grid policy and Inductor launch-ABI patching (#837, #849), the FlashInfer pin and compiler-worker initialization (#907), `CheckpointOverlay` in the recipe registry (#475), Ada offload preparation (#894), signed-export preflight (#829) and per-host RoCE device and traffic-class selection (#803). The fork's `deploy` lacks all of it, and one fork patch — the persisting-L2 bound — is now redundant because upstream merged it as `e12eb2a5`.

## What Changes

- Replay core `deploy` from `de91bf16` onto `86018cf1` on a `wt/` branch, with backup tags, an upstream baseline at the target, a conflict log and `FORK.md` steps 1–9.
- Replay recipes `deploy` from `6c89721e` onto `8ce927aa` in the same move, then lock `ignition` at the final core commit and `uv.lock` with the image's uv.
- Retire the persisting-L2 patch from the stack and README's patch table, naming `e12eb2a5`; `pr/persisting-l2-bound` stays closed.
- Take upstream's FlashInfer pin `de3a55e7` (the base already pins its ancestor `3c5c7b14`) and show the fork's FlashInfer cases still pass on it, which is how the `kernel-preparation` requirement is re-proved on the new base.
- Give every active patch in `README.md` a verdict on the new base (kept, adapted, or retired with the superseding commit), each kept or adapted verdict resting on a probe that fails on unpatched upstream.
- Judge the steering sidecar for retirement first: upstream recipes `458ff567` (#108), inside `6c89721e..8ce927aa`, adds `components/steering.py`, `--steering-sidecar` and `core_parameters.steering_scale` for `qwen38`.
- Re-home the fork's GHCR-publish and `-rN` release-tag text into upstream's `docs/packaging-and-release.md` and repair every `README.md`, `AGENTS.md` and `FORK.md` link into documentation the range deletes.
- Build the release image `local/flare-ignition:0.7.3-r1` from the gated commits and hand its tag to the operator.
- Record the move in both forks' `base/current`, `README.md` patch tables, `FORK.md` base line and `docs/TODO.md`.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- none: the move changes no requirement; `fork-base-move` and `release-versioning` govern it as written (`.openspec.yaml`: `skip_specs: true`). The `kernel-preparation` requirement that a compiling worker publish its planned Triton programs keeps holding on the new base, now through upstream's `ignition/runtime_patches/workers.py` rather than the fork's pin.

## Impact

- Core fork `Raydius/flare-local-inference`: new `wt/` branch and worktree; 186 fork commits replay onto `86018cf1`; `deploy` moves only after the operator's served report.
- Recipes fork `Raydius/hyperflare-recipes`: 110 fork commits replay onto `8ce927aa`; its `pyproject.toml` and `uv.lock` re-pin the core commit.
- FlashInfer: the pin advances from `3c5c7b14` (pinned by the base, unchanged by the stack) to upstream's `de3a55e7`; a failing fork case stops the move and reports.
- Image recipe `~/LocalApps/vllm-env/build/flare-ignition/`: gate and release builds, CPU-only test containers capped at 14 GiB, no GPU use by the agent.
- Console `~/LocalApps/vllm-env`: served profiles keep their image digests until the operator re-points them; no profile is created or edited here.

## Blast Radius

1. grepped `git rev-list --left-right --count upstream/main...origin/deploy` — 108 commits behind, 186 ahead, merge base `de91bf16` (re-measured against `86018cf1`, 2026-12-09).
2. grepped `git log --oneline de91bf16..86018cf1` — 108 commits; `v0.7.0` through `v0.7.3` lie inside the range.
3. grepped the intersection of `git diff --name-only de91bf16...026d20da` and `de91bf16...deploy` — 43 paths, including `helios/src/scheduler.rs`, `helios/src/server/{runtime,request}.rs`, `helios/src/runtime_core/{mod,protobuf,describe}.rs`, `helios/src/model/*.rs`, `helios/proto/runtime_core.proto`, `flare-cli/src/{cli,main}.rs`, `ignition/registry.py`, `ignition/cli/{bench,preparation,serve}.py`, `ignition/preparation/{aot,inductor_tuning,rebuild_manifest,runtime_core_pb2}.py`, four `Cargo.lock` files, `AGENTS.md`, `README.md`, `docs/*`, `helios/model-contract.md` and `tests/preparation/test_checkpoint_source.py`.
4. grepped `git merge-tree --write-tree --merge-base=de91bf16 86018cf1 deploy` — 16 conflicted paths, the same set measured at `c55234cd` and `026d20da`: `AGENTS.md`, `docs/TODO.txt`, `docs/{cli-design,container,core-format-design,orbit,orbit-proposals,release,runtime-core-design}.md`, `helios/model-contract.md`, `helios/src/runtime_core/mod.rs`, `helios/src/server/request.rs`, `ignition/preparation/{aot,inductor_tuning,runtime_core_pb2}.py` and `ignition/registry.py`.
5. grepped `git log --oneline de91bf16..026d20da -- helios/src/runtime_core/mod.rs` — `e12eb2a5` (#622) carries the persisting-L2 device bound, so the fork's patch of the same file is redundant.
6. grepped `git show 86018cf1:helios/proto/runtime_core.proto` — upstream `FrontendContract` ends at field 10 and `ImagePreparationKind` at `PADDED_GRID_IMAGE_PREPARATION = 10`; the fork's `block_end_marker = 11` and `MUSE_GLIMMER_IMAGE_PREPARATION = 11` stay free (the proto is unchanged between `026d20da` and `86018cf1`).
7. grepped `git ls-tree -r --name-only 026d20da -- ignition/runtime_patches` — nine files including `workers.py`, `static_triton.py`, `memory_planning.py`, `dynamo.py`, `functionalization.py`, `triton.py`, `operator_layouts.py` and `scheduler.py` (from #837, #849, #907); the fork changes none of these paths.
8. grepped `pyproject.toml:47` at `86018cf1` — fork pins FlashInfer `3c5c7b14`, upstream pins `de3a55e7`; in `~/dev/flashinfer`, `git merge-base --is-ancestor 3c5c7b14 de3a55e7` is true (re-proved 2026-12-09; `#803` left the pin unchanged).
9. grepped `git diff --stat de91bf16...upstream/main -- ignition/components` — `capacity.py` (+190/−48) and `flashinfer_sampling.py` (+26/−6) changed; the fork changes neither.
10. grepped `git diff --stat de91bf16...86018cf1 -- ignition/preparation` — 36 files, +4,695/−758, the pipeline the fork's `--recipe`, `--draft-model` and rebuild-record commits change.
11. grepped `git log --oneline de91bf16..86018cf1 -- docs/TODO.txt` — 43 upstream commits, 80 added lines (unchanged by `#803`), to the file the fork renamed to `docs/TODO.md`; `git diff --filter=RC --name-status` finds no rename in the range, so `FORK.md` step 4's split replay does not apply.
12. grepped `git merge-tree --write-tree --merge-base=6c89721e 8ce927aa deploy` in the recipes clone — 21 conflicted paths, the same set as at `e546475b`: `docs/TODO.txt`, `docs/model-preparation.md`, `hyperflare_recipes/components/{candidate_selector,gated_delta,paged_batch,parallel_draft,steering}.py`, `hyperflare_recipes/parameters.py`, `hyperflare_recipes/recipes/__init__.py`, `hyperflare_recipes/recipes/muse_spark/frontend.py`, `hyperflare_recipes/recipes/qwen38/{bootstrap,decoder,dflash,recipe,steering}.py`, `hyperflare_recipes/recipes/qwen38_dense/decoder.py`, `tests/{cli/test_draft_checkpoints,preparation/test_rebuild_manifest,recipes/test_steering_sidecar,reference/test_speculative_workload}.py` and `uv.lock`.
13. grepped `git rev-list --count 6c89721e..8ce927aa` in the recipes clone — 134 commits from `6c89721e` to `8ce927aa`; the fork carries 110 commits on `deploy`.
14. grepped `git show 8ce927aa:uv.lock` in the recipes clone — recipes `8ce927aa` locks upstream core `026d20da`, an ancestor of `86018cf1`, so the recipes target already pairs with a core commit inside the moved range.
15. grepped `git log --oneline de91bf16..026d20da -- ignition/registry.py` — `aa2fdcd4` (#475 CheckpointOverlay) rewrites the registry (+294) under the fork's `--recipe` selection (fork commit `8dc3f5cd`).
16. grepped `git grep -n 'generation_defaults\|max_context_tokens\|chat_template' 026d20da -- flare-cli/src/cli.rs` — no hit; the fork's three serving flags stay needed, and `flare-cli/src/cli.rs` is in the 43-path intersection.
17. grepped `git tag --list 'v*' --merged 86018cf1` — `v0.7.3` is the newest upstream release tag that is an ancestor of `86018cf1` (measured 2026-12-09 after the owner's re-goal), so the release is `v0.7.3-r1`.
18. grepped `git diff --name-status de91bf16..86018cf1 -- docs/` — eleven deletions (`container.md`, `core-design.md`, `debian.md`, `model-storage.md`, `operating.md`, `orbit-proposals.md`, `release.md`, `roce-ring.md`, `scheduling-oracle.md`, `scheduling-utility.md`, `tp-checkpoint-layout.md`; unchanged by `#803`) against upstream's new `docs/packaging-and-release.md` and `docs/packed-prefill-design.md`; at propose time `FORK.md`, `README.md` and `AGENTS.md` still linked several deleted names — task 2.1's re-home commit repaired every such link (verified empty at the final tip).
19. grepped `git grep -c 'RequestSpec {' deploy 86018cf1 -- helios/src` — 65 against 70 (`#803` adds none): five upstream-added exhaustive literals carry no `atomic_spans` (`helios/src/scheduler.rs:164`), so they merge cleanly and break the Helios test build.
20. grepped `git show 86018cf1:ignition/runtime_patches/__init__.py` — it raises unless `torch` is exactly `2.14.1+cu132` and `triton` exactly `3.8.0` (lines 21–22, unchanged by `#803`), and folds the patch sources into the compiler cache tag; no CPU suite imports the module, and `git diff --name-only de91bf16...deploy -- ignition/runtime_patches` is empty.
21. grepped `git log --oneline 6c89721e..8ce927aa -- hyperflare_recipes/components/steering.py` in the recipes clone — `458ff567` (#108) adds upstream's steering sidecar for `qwen38` and `deepseek41`, the feature of fork commit `fe18f3dc`.
22. grepped `git show 86018cf1:helios/src/server/request.rs` against `helios/src/server/request.rs:441` — upstream's `preserve_message_anchor` condition (`86018cf1:helios/src/server/request.rs:519`) is still `OutputStart::Reasoning` only (`#803` left request.rs untouched), so the fork's block-end-marker clause is not absorbed and `#810`/`#899`'s TML rewrite is the only reason that path conflicts.

Re-frozen twice 2026-12-09 by task 1.1's move-ahead rule. Re-freeze #1, before the replay: `upstream/main` had advanced past the named targets, so `T` was `026d20da` (`c55234cd` plus #894 and #829) and `R2` `e546475b`. Re-freeze #2, mid-replay by owner decision after upstream released `v0.7.3`: `T` = `86018cf1` (`#803` above `026d20da`) and `R2` = `8ce927aa` (the last upstream recipes commit dated before `T`'s commit time; upstream recipes tip `ae8bd448` postdates it). `#803` left the proto, the FlashInfer pin `F` = `de3a55e7`, the `runtime_patches` module, the docs-deletion set and the `docs/TODO.txt` additions unchanged, and the 16-path and 21-path conflict sets are identical, so only entries 1, 2, 4, 6, 8, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21 and 22 above needed re-measurement (done 2026-12-09). `v0.7.3` lies inside the range, so the release name moved from `v0.7.2-r1` to `v0.7.3-r1`. The replays ran at the re-freeze #1 targets and were advanced one base step to the re-freeze #2 tips with zero new conflicts; task 2.3's audit and the task 4.1 gate run at the final targets.

Lessons consulted: `openspec/lessons.md` entries `a-base-move-is-proven-by-a-served-export`, `judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `check-upstream-for-the-fix-before-writing-it`, `a-rebase-tests-only-the-target-the-owner-named` and `serve-from-the-operators-running-profile`.
