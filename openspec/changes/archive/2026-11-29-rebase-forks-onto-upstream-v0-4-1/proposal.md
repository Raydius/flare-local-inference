# Move the core and recipe forks onto upstream past v0.4.1 and release them as v0.4.1-r1

Tier: 3 — above the suggested 2: the move rewrites `deploy` in two repositories across 246 commits, as the Tier 3 move of 2026-11-26 did
Type: feature

## Stated Requirements

- "Create a plan to rebase the fork to the latest 0.4.1 upstream commit as the fork's own `0.4.1-r1`"
- "I use A16" (2026-11-28, on whether the fork serves Qwen3.8 Flash Next with A16 decode on)
- "Retarget to tips" (2026-11-28, when upstream had moved past the planned core `a54a8b8a` and recipes `013a3bb0` before task 1.1)

Assumed: "the latest 0.4.1 upstream commit" is the core `upstream/main` tip as fetched on 2026-11-28, `9375d679`, 12 commits past tag `v0.4.1` (`c9935887`) and 32 past the fork base `c915b5f0`; it contains PR #212's merge `d3d0e783`. Targets are frozen by commit when the replay starts.
Assumed: the recipes fork moves to upstream recipes `main` `72498d4a` (39 commits past `7d70e230`), which contains recipes PR #68's merge `8ba8b287`, and FlashInfer to `335459b2`, the revision `72498d4a` locks.
Assumed: "rebase" is a replay of the fork's commits with no merge commit, per `FORK.md` "Moving to a newer upstream": 160 core commits on `c915b5f0` and 86 recipes commits on `7d70e230`.
Assumed: the release is tag `v0.4.1-r1` in both forks, because `v0.4.1` is the newest upstream tag that is an ancestor of the target; the images are `ghcr.io/raydius/hyperflare-inference:0.4.1-r1` and `local/flare-ignition:0.4.1-r1`.
Assumed: `patch/06` and `patch/07` retire for Qwen3.8 Flash Next, superseded by `d3d0e783` and `8ba8b287`, and the recipes fork's attention-factor commit `87c08409` retires with them; the served profile moves from `--rope-parameters` to a checkpoint directory of the same weights whose `config.json` carries the model card's YaRN block.
Assumed: the dense Qwen recipe's rope scaling (`daisyrose-27b-yarn4`), which depends on `patch/06`'s `RopeScaling`, is adapted to the same config-driven mechanism, taking frequencies and the attention factor from the Transformers reference.
Assumed: every fork preparation flag that is specific to a recipe (`--draft-model`, `--recipe` and others the verdicts find) is ported to upstream's `RecipeParameters` (#545, recipes #54) or keeps a core flag only where upstream's own design puts universal flags.
Assumed: the console in `~/LocalApps/vllm-env` passes A16 decode and the speculative method as export flags (`--force-moe-decode-a16`, `--speculative-method`), because `v0.4.1` rejects both configuration keys; that console change is a task of this change, committed in `vllm-env`.
Assumed: the profile that specifies the served package is the one the console serves on 2026-11-28, "2026-11-27 Flare v0.3.2-r2 YaRN attention factor" (eight sequences, 1,048,576 tokens, DFlash2 draft, MXFP8 draft head, A16 decode); its copy changes only the image, the checkpoint directory and the flag forms above.
Assumed: Muse Glimmer and Elephant-1 each get one export that serves on the new stack, in the same GPU-0 window as the Qwen export, which starts on the operator's go.
Assumed: the work runs on branch `wt/rebase-forks-onto-upstream-v0-4-1` in each fork and reaches `deploy` when the change closes; tagging and publishing run after close.

## Why

Upstream released `v0.4.1` and merged the fork's YaRN contribution (#212, recipes #68). The fork's base `c915b5f0` lacks both, so the fork carries two patches upstream now replaces, and its published `v0.3.2-r2` artifacts lack the YaRN attention factor.

## What Changes

- Replay both forks onto the frozen targets with backup tags, upstream baselines, conflict logs and gates, per `FORK.md`.
- Port the fork's recipe-specific flags and recipes onto upstream's `RecipeParameters` and per-recipe CLI, and its recipe collective uses onto the wrappers upstream moved into `hyperflare_recipes`.
- Retire `patch/06`, `patch/07` and the attention-factor commit for Qwen3.8 Flash Next; adapt the dense recipe's rope scaling to the config-driven mechanism.
- Give every active patch a verdict against what upstream added in the range.
- Re-cut or retire the FlashInfer pin on `335459b2`.
- Change the console to pass A16 decode and the speculative method as export flags.
- Export the operator's profile, Muse Glimmer and Elephant-1 on the new stack and serve them.
- Record the move in both forks' `README.md` and `FORK.md`.
- Release steps, after close and never as tasks: tag `v0.4.1-r1` in both forks, let the container workflow publish the serving image, pull it and check `flare --version`.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `rope-scaled-export`: the fork's flag- and alias-based rope scaling leaves; a rope-scaled export is selected by the checkpoint configuration, for the dense recipe as well.
- `release-versioning`: the pairing example and the tag forms name `v0.4.1-r1`.
- `fork-base-move`: a move whose range moves code between the repositories again (collectives) and changes how recipes declare flags.

## Impact

- Core fork `Raydius/flare-local-inference` and recipe fork `Raydius/hyperflare-recipes`: `deploy` is rewritten in both at close.
- FlashInfer fork `Raydius/flashinfer`: the eviction commit and the Gated DeltaNet head-ratio patch are re-cut on `335459b2` or retired.
- `~/LocalApps/vllm-env`: the console's Flare fields and the image recipe `build/flare-ignition/`.
- GPU 0: one serving-instance stop for three exports.
- A new checkpoint directory for the served weights with the YaRN block in its `config.json`.

## Blast Radius

1. grepped `git rev-list --count c915b5f0..deploy` — 160 fork commits in core; recipes `git rev-list --count 7d70e230..deploy` — 86.
2. grepped `git log c915b5f0..upstream/main` — 32 upstream commits to `9375d679`; `v0.4.1` is `c9935887`; `d3d0e783` is PR #212's merge.
3. grepped `git log 7d70e230..upstream/main` in the recipes clone — 39 commits to `72498d4a`; `7aa826e3` migrates every recipe to `RecipeParameters`, `ddea7593` receives the collective wrappers, `60411f1f` declares speculative method metadata, `8ba8b287` is recipes PR #68's merge.
4. grepped the intersection of `git diff --name-only c915b5f0 deploy` and `c915b5f0 upstream/main` — 36 paths outside `openspec/`, 15 of them in `ignition/` (`cli/__init__.py`, `cli/config.py`, `cli/help.py`, `declaration.py`, `planning.py`, `preparation/rebuild_manifest.py`, `registry.py` among them).
5. grepped the same intersection in the recipes fork — 31 paths, including `qwen38/attention.py`, `qwen38/bootstrap.py`, `qwen38_dense/recipe.py`, `components/parallel_draft.py`, `components/packed_speculation.py` and `uv.lock`.
6. grepped `git diff --name-only --diff-filter=D c915b5f0 upstream/main` — `ignition/components/collectives.py` and 14 collective and AOT-group tests leave core; upstream `4d957175` moves the wrappers to the recipes repository.
7. grepped `git show v0.4.1:ignition/cli/config.py` (via #545's commit body, `698ee450`) — `config.toml` rejects `force_moe_decode_a16`, `speculative_method`, `image_concurrency`, `speculative_token_capacity` and `speculative_graph_budget`.
8. grepped `force_moe_decode_a16` in the console's `console/flare_params.py` (vllm-env, line 368) — the console's A16 field is a configuration key gated on `--force-moe-decode-a16` in the image's bare `ignition export --help`, which `v0.4.1` no longer lists.
9. grepped `GET /api/profiles` on the console — the running profile "2026-11-27 Flare v0.3.2-r2 YaRN attention factor" sets `export:--rope-parameters`, `export:--recipe qwen38`, `export:--draft-model incoai/Qwen3.8-Flash-Next-DFlash2`, `config:defaults.speculative_method dflash2` and `config:preparation.force_moe_decode_a16 true`.
10. README.md:57 — `patch/06`; README.md:60 — `patch/07`; both say they retire when #212 and recipes #68 merge.
11. grepped recipes `upstream/main:hyperflare_recipes/recipes/qwen38/recipe.py` — `force_moe_decode_a16` is a recipe parameter with the flag `--force-moe-decode-a16`, default off; no `qwen38` default changed against `7d70e230`.
12. grepped `git grep -- '"--draft-model"\|"--recipe"\|"--rope-parameters"' upstream/main` in both clones — none; the three fork flags have no upstream counterpart.
13. grepped recipes `upstream/main:uv.lock` — `ignition` locked at `d3d0e783`, FlashInfer at `335459b2`; the fork locks FlashInfer `675984cd`.
14. .github/workflows/container.yml:9 — the tag filter already admits `vX.Y.Z-rN`.
15. grepped `git diff c915b5f0 v0.4.1 -- docs/design-review.md` — two upstream commits (`353551e9`, `d7031b37`) change it, so the `design-review=` digest of every commit after the move changes.
16. grepped the console's DaisyRose profile "2026-11-19 Flare DaisyRose-27B DSpark c16 YaRN4" — it exports the dense recipe with `--rope-parameters`, the path the dense adaptation replaces.
17. grepped `git diff --name-only a54a8b8a 9375d679` against the fork's changed paths — the three core commits added by the retarget (#573, #506, #502) share `docs/TODO.txt`, `docs/cli-design.md`, `docs/core-format-design.md` and `flare-cli/src/cli.rs` with the fork (`flare-cli/src/cli.rs` carries `80ba4af5` and `89d1176a`); none touches `ignition/` or `helios/proto/`.
18. grepped `git diff --name-only 013a3bb0 72498d4a` in the recipes clone — `72498d4a` changes `qwen38/state.py`, which the fork also changes, and `72494813` moves the FlashInfer lock from `0ddf1a46` to `335459b2`.

Lessons consulted: `openspec/lessons.md` entries `serve-from-the-operators-running-profile`, `a-replacement-core-keeps-the-replaced-profiles-capabilities`, `a-base-move-is-proven-by-a-served-export`, `judge-a-patch-against-what-upstream-added-not-what-it-lacks`, `check-upstream-for-the-fix-before-writing-it` and `a-console-script-runs-again-in-spawned-workers`.
