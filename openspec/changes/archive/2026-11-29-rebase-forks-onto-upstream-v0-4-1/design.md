# Design — rebase-forks-onto-upstream-v0-4-1

## Approach

### Names used below

- `B` = core `c915b5f0`, the base `deploy` sits on; `T` = core `9375d679`, the target (`upstream/main` on 2026-11-28, 12 commits past `v0.4.1` `c9935887`).
- `R1` = recipes `7d70e230`, the recipes fork's base; `R2` = recipes `72498d4a`, its target.
- `F0` = FlashInfer `675984cd`, the fork's pin; `F` = FlashInfer `335459b2`, the revision `R2` locks.
- Scratch directory: `~/models/.cache/rebase-v0.4.1/` (worktrees, baselines, logs; never `/tmp`, which Docker cannot mount).

### Shape of the range

- `B..T` holds no directory rename inside core. It moves code to the recipes repository once: `4d957175` deletes `ignition/components/collectives.py` and its tests, and recipes `ddea7593` receives them. No fork commit changes a moved file (the path intersection of task 1.3 lists none), so no division between the repositories is needed; a sweep replaces imports of the moved modules.
- `698ee450` (#545) and recipes `7aa826e3` (#54) replace per-recipe flags, capability fields, `config.toml` overrides and manifest assembly with `RecipeParameters`. Most of the 36 core and 31 recipes overlap paths come from this pair.
- `d3d0e783` (#212) and `8ba8b287` (recipes #68) carry the fork's YaRN contribution upstream.

### Sequence

1. Freeze `T`, `R2` and `F`; branch `wt/rebase-forks-onto-upstream-v0-4-1` from `deploy` in each fork; tag `deploy`, the `patch/NN` branches and `base/current` as `backup/pre-rebase-20261128-*`.
2. Upstream baselines with no fork code, in CPU containers from a `local/flare-ignition` image (FORK.md step 3): core at `T`, recipes `R2` installed against `T`.
3. A flag inventory before the replay: every flag of `ignition export --help`, `ignition debug-serve --help`, `ignition bench --help` and `flare run --help` from the `0.3.2-r2` image, with the owner it takes on the new base (universal core flag, a `RecipeParameters` field of a named recipe, or retired).
4. One replay per fork with a copy of `scripts/fork/rebase.sh`, `diff3`, `rerere` with unverified entries moved aside, one log line per conflicted commit; resolve to upstream's structure.
5. Ports above the replayed stacks, one commit each: fork flags onto `RecipeParameters`; fork recipes (Muse Glimmer, Elephant-1, DSpark and DaisyRose, history drafts) onto upstream's declarations; speculative method metadata; moved-module imports.
6. Retirements above the ports: `87c08409` and the recipes fork's rope-scaling code for Qwen3.8 Flash Next; the dense recipe's adaptation in the same commit series. Core's `patch/06` and `patch/07` conflict with `d3d0e783` and leave in the core replay as superseded commits (FORK.md step 7), so their retirement in core is a check.
7. FlashInfer pin decision, recipes lock on the final core commit, gates, verdicts, records.
8. Console change in `vllm-env`; image builds; one GPU-0 window for three exports; release steps after close.

### Decisions

**D1 — Target is upstream `main`, frozen by commit.** The tag `v0.4.1` lacks #212 and recipes #68, so moving there would keep `patch/06` and `patch/07` for one more release. `T` and `R2` are fixed when task 1.1 runs; an upstream commit landing later is not followed.

**D2 — Ports come after the replay, not inside it.** Conflicts are resolved to make each replayed commit fit upstream's structure with the fork behaviour it had; turning a fork flag into a `RecipeParameters` field is a design change, made once, above the stack, where it is tested on its own. A replayed commit that cannot build without the port keeps the old form until the port commit.

**D3 — Flag owners follow upstream's split, and `--recipe` drives both parse stages.** `--recipe` selects the recipe for a checkpoint directory before any recipe is known, so it stays a universal core flag; the fork passes it into `T`'s parse-time resolution (`ignition/cli/__init__.py:348-356`) and its help path (`_match_offline`, `:294-308`), so a directory exported with `--recipe` parses, shows help and validates with that recipe's parameters. `--draft-model` is read only by recipes that draft (`qwen38`, `qwen38_dense`, `muse_glimmer_nvfp4`), so it becomes one shared `ParameterGroup` in `hyperflare_recipes/components/` that those recipes compose, and `qwen38`'s `prepare` reads it before downloading the pinned draft. Both are recorded with `repro_always`, so a package's reproduction arguments name them. `dspark`'s draft-token and draft-head limits, which `T`'s `SpeculativeMethod` cannot hold, move into `qwen38_dense`'s `validate`. `flare run` flags (Rust, `flare-cli`) are outside #545 and are judged as before.

**D4 — Qwen3.8 Flash Next rope scaling is upstream's.** `RopeScaling`, the `qwen3.8-flash-yarn4` alias, `--rope-parameters`, the fork's `interpolated_frequencies` use in `qwen38` and the attention-factor commit leave the stack. The served profile points at a checkpoint directory of the same weights whose `config.json` carries the model card's YaRN block, built with hard links as in `rework-pr212-config-driven-yarn` task 5.1 (the console mounts only the checkpoint folder).

**D5 — The dense recipe takes the same mechanism.** `qwen38_dense` reads `text_config.rope_parameters` through `inspect_replacement`, validates it with the rules `qwen38`'s `serving_context` applies, and builds its tables from `ROPE_INIT_FUNCTIONS["yarn"]` with the attention factor, as `8ba8b287` does for `qwen38`. The `daisyrose-27b-yarn4` alias is removed. The DSpark draft's rotary follows the draft's own configuration (YaRN factor 32 over 8,192 positions) and takes none of the target's scaling, as on `deploy`.

**D6 — The console asks the recipe which flags it takes, and refuses instead of dropping.** On `T` the bare `ignition export --help` lists only the universal flags, so the console's probe, its cache and its drop rule (`console/flare_params.py:464-468`, `:491-498`, `:541-553`, `:603-608`) would remove A16, the speculative method and every recipe flag the served profiles set, with only a log line. The console probes `ignition export <checkpoint> --recipe <recipe> --help` (which D3 makes work for a directory) and caches flags per image and recipe; it sends `--force-moe-decode-a16` and `--speculative-method <method>` as export flags to images whose Ignition rejects the configuration keys, keeps the keys for older images, gates the three other removed keys (`image_concurrency`, `speculative_token_capacity`, `speculative_graph_budget`) the same way, and refuses an export whose filled rebuild field the image does not accept. A profile's stored values do not change.

**D7 — The FlashInfer pin follows FORK.md.** Run the fork's three eviction cases on unmodified `F`: all pass, pin `F` and retire the commit; the stub-rejection or `compile_compress` case fails, cherry-pick the fork's commit onto `F` as `evict-planned-jits-335459b2`. `patch --dry-run` the Gated DeltaNet head-ratio patch on the selected revision.

**D8 — Proof is a served export (lesson `a-base-move-is-proven-by-a-served-export`).** Before the window, the pinned FlashInfer's GPU tests for the kernels `qwen38` prepares and the fused-rotation CUDA test run on GPU 1. In the window, three exports: the copy of the running profile, Muse Glimmer and Elephant-1. For each, the plan report's parameters are compared with every rebuild field the profile fills, so a dropped flag fails the check. The Qwen served checks are also the `fork-base-move` requirement's four and the passkey task at 200,000 and 1,000,000 tokens.

**D9 — Release tooling needs no code change.** `container.yml` and `scripts/set_release_version.py` already accept `vX.Y.Z-rN`, and `build.sh` already takes a version. Every commit after the move carries the `design-review=` digest of `T`'s `docs/design-review.md`.

### Explicit rejections

- Moving to tag `v0.4.1` — rejected: it keeps two patches upstream has merged (D1).
- A staged replay that gates at `698ee450` and recipes `7aa826e3` first — rejected: upstream never locked that pair, so the intermediate gate would test a combination upstream did not test.
- Keeping `--rope-parameters` for profiles that use it — rejected: upstream's maintainer rejected the flag, and a config-driven directory gives the same context.
- Teaching the fork's Ignition to accept `force_moe_decode_a16` in `config.toml` again — rejected: it reintroduces the recipe-specific configuration #545 removed; the console change is smaller.
- Squashing the stack per patch — rejected, as on 2026-11-26: the per-commit history is the fork's record.

## External Review

### Peer Review Verdict

Quorum: achieved (weight 3/3, escalated to tier 1)
Certainty: 0.87
Caller Agreement: 0.4
Arbiter: ok
Sources:
- anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.9
- local-ai-qllm (qLLM) — ok, agreement 0.55
- google-gemini-rpa-models-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.85
- deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.85

### Review Feedback

Consensus feedback recorded verbatim:
- "Freeze targets and create backup tags and wt/ branches; record upstream-only CPU pytest and cargo baselines." — ACCEPTED: Sequence steps 1 and 2.
- "Replay core first with rebase --onto --update-refs (diff3, rerere, conflict log, resolving to upstream structure), then replay recipes onto 013a3bb0 locked to the exact final core commit." — ACCEPTED: step 4 and the lock in step 7.
- "Move flags into per-recipe RecipeParameters so they appear in ignition export MODEL --help: force_moe_decode_a16, speculative_method, --draft-model, rope override, and --recipe where needed." — ACCEPTED in part: D3 makes `--draft-model` a recipe parameter group; `--force-moe-decode-a16` and `--speculative-method` already are upstream's; `--recipe` stays a universal core flag because it is read before a recipe is chosen; a rope override is REJECTED (D4, D5).
- "Do not keep rejected global config keys; use a narrow legacy translator only if needed." — ACCEPTED for the first half (D6, Explicit rejections); the translator is REJECTED: the console already knows each image and can send the flag form, so Ignition needs no compatibility path.
- "Adopt upstream #212/#68 YaRN ... and retire duplicate RopeScaling/rope-table code, keeping the fork's aliases (qwen3.8-flash-yarn4, daisyrose-27b-yarn4) and attention-factor fix only where upstream does not apply it, applied exactly once." — ACCEPTED except the aliases, REJECTED: upstream's alias rule and #212's review reject an alias for the same weights, and the config-driven directory gives the same context. "Applied exactly once" is ACCEPTED as a task check: no fork recipe applies a second factor, and the dense tables equal the Transformers reference.
- "Keep fork-only recipes (Muse Glimmer, Elephant-1, DSpark/DaisyRose) in the recipes repo as RecipeParameters with dflash2 method metadata; move collective wrappers to recipes." — ACCEPTED: Sequence step 5; the wrappers are moved by upstream itself, and the fork only replaces imports.
- "Keep runtime patches (FlashInfer pin plus eviction, Gated DeltaNet, Helios/L2, flare run flags) and rebase them onto DispatchRing/TP16/batch capacities." — ACCEPTED: the Helios verdicts are judged against upstream's DispatchRing (#556, `da752e07`) and batch capacities (#555), and the pin by D7.
- "Give each patch a kept/adapted/retired verdict with a probe failing on unpatched upstream, and check for silent merges (range-diff, imports, enumerations)." — ACCEPTED: step 7, per FORK.md steps 8 to 10.
- "Update the console to read per-model help or schema instead of bare export help." — ACCEPTED: D6.
- "Build the image from the two frozen commits and prove the operator's Qwen3.8 Flash Next profile (A16, dflash2, rope parameters, draft model) serves before tagging both repos v0.4.1-r1 and publishing." — ACCEPTED: D8; the rope parameters reach the export through the checkpoint directory (D4).
- "Main risks: silent loss of A16 through the console gate or dropped flags, YaRN applied twice, collective import breakage, uv.lock/FlashInfer/recipes-lock mismatch, and design-review digest trailer drift." — ACCEPTED: each is a task check (the plan report's A16 entry, the flag inventory, the single-factor check, the moved-module sweep, `build.sh`'s lock check, the digest computed per commit).

The 0.87 certainty and 0.4 caller agreement come from one disagreement: the peers keep the fork's YaRN aliases and an override flag, and this design retires them for upstream's config-driven mechanism. That is the design's deliberate choice (D4, D5), recorded under Explicit rejections.

## Bomb-squad findings

- A16 decode and the speculative method vanish with no error even under the planned console change: `T`'s help path matches only aliases and declared repositories (`T:ignition/cli/__init__.py:294-308`, `:332-341`), and the console's probe, cache and drop rule (`console/flare_params.py:464-468`, `:491-498`, `:541-553`, `:603-608`; `console/launchers/docker.py:727-750`) skip what the bare help omits — fixed: 3.1, 6.1, 7.1
- Every recipe flag the served profiles set is dropped the same way, because the universal `RecipeParameters()` exposes no speculation, vision, prompt-logprob or mixed-prefill flags (`T:ignition/parameters.py:1411-1415`; `console/launchers/docker.py:1004`): `--mtp-draft-tokens`, `--no-mtp-adaptive-verification`, `--draft-head-quantization`, `--online-mxfp8`, `--prompt-logprobs` — fixed: 6.1, 7.1, 7.2, 7.3
- Porting `--draft-model` into a recipe group makes the console's `_refuse_export` reject every DFlash2 profile against the bare flag list (`console/launchers/docker.py:1005-1019`) — fixed: 6.1
- `--recipe` is ignored at parse time: `T` resolves the model with no `recipe_name` (`T:ignition/cli/__init__.py:348-356`), so an Elephant-1 directory, whose architecture `qwen38_dense` also declares (recipes `deploy:hyperflare_recipes/recipes/elephant1/recipe.py:40`, `qwen38_dense/recipe.py:83`), parses with the dense recipe's flags — fixed: 3.1
- Directory exports stop recording `--recipe` and `--draft-model`: `T`'s reproduction arguments come only from `params.reproduction_args` (`T:ignition/preparation/rebuild_manifest.py:231-261`), and the fork's test reads the static parser (`tests/cli/test_reproduction_arguments.py:13`) — fixed: 3.1
- A ported `--draft-model` would be accepted by `qwen38` and never read: `R2`'s `prepare` always downloads the pinned draft (recipes `R2:hyperflare_recipes/recipes/qwen38/recipe.py:139-148`; fork read at `deploy:…/qwen38/recipe.py:62`) — fixed: 3.1
- `dspark` loses its `max_draft_tokens=7` and empty draft-head limits, which `T`'s `SpeculativeMethod` has no field for (recipes `deploy:hyperflare_recipes/recipes/qwen38_dense/recipe.py:119-124`; `T:ignition/declaration.py:172-178`) — fixed: 3.2
- The DaisyRose profile on a `0.4.1-r1` image would degrade to a 262,144-token DFlash2 package: `--rope-parameters` retires, `speculative_method dspark` is a gated key, and the recipe default is `dflash2` (recipes `deploy:hyperflare_recipes/recipes/qwen38_dense/recipe.py:37`) — fixed: 6.1, 8.1 (the profile stays on its image; its YaRN directory and flag forms are recorded as the migration)
- Three console configuration keys have no gate and `T` rejects them (`console/flare_params.py:352-357`; `T:ignition/cli/config.py:26`) — fixed: 6.1
