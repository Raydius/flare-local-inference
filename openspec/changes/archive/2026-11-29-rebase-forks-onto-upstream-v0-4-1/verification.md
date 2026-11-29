# Verification — rebase-forks-onto-upstream-v0-4-1

## Verdict: PASS-WITH-FINDINGS

Date: 2026-11-29
Tier: 3
Basis: full
Depth: full

Review scope: the commits this change wrote above the replayed stacks, in three repositories. Core is `810af20a..8bbcec10` plus the change's own proposal, design and specs. Recipes is `170e8cfe..277faa69`, and the console (`~/LocalApps/vllm-env`) is `981faea..420e583`. The 158 replayed core commits and 82 replayed recipes commits were judged through task 5.2's range-diff, import, untouched-file and enumeration checks, not re-reviewed line by line.

## Dimensions
- Implemented: all 20 checked boxes hold; each cited artifact was opened and quoted below. Core sits on `9375d679` (`git merge-base HEAD 9375d679` is `9375d679`), recipes on `72498d4a`, and the images exist as recorded. No QA goal applies: the proposal carries no `QA goal:` line and names no release-QA item.
  External artifacts opened per box (scratch directory, recipes fork and console):
  - Box 1.1: ~/models/.cache/rebase-v0.4.1/refs.txt read: core T upstream/main 9375d679
  - Box 1.2: ~/models/.cache/rebase-v0.4.1/baseline/T/pytest-summary.txt read: 9 failed, 2381 passed, 446 skipped, 2 errors
  - Box 1.3: ~/models/.cache/rebase-v0.4.1/inventory.tsv read: --draft-model row with its owner
  - Box 2.1: ~/models/.cache/rebase-v0.4.1/replay/core-conflicts.log read: c25bc4e5 DROPPED superseded by T d3d0e783
  - Box 2.2: ~/models/.cache/rebase-v0.4.1/replay/recipes-conflicts.log read: 55c3623b DROPPED superseded by R2 8ba8b287
  - Box 3.1: ~/models/.cache/rebase-v0.4.1/cli-check/dir-help.txt read: --draft-model DIR listed
  - Box 3.2: ~/models/.cache/rebase-v0.4.1/cli-check/export-help.txt read: elephant-1-9b listed
  - Box 4.1: ~/models/.cache/rebase-v0.4.1/retire-check/steps.log read: rope-parameters exit=2
  - Box 4.2: recipes tests/recipes/test_qwen38_dense_rope_scaling.py read: the Transformers reference comparison test
  - Box 5.1: ~/models/.cache/rebase-v0.4.1/verdicts.md read: selected revision d0301ec6
  - Box 5.2: ~/models/.cache/rebase-v0.4.1/gate/fix/cargo-helios.log read: 1709 passed; 1 failed (the baseline T failure)
  - Box 5.3: ~/models/.cache/rebase-v0.4.1/verdicts.md read: patch/06 retired by d3d0e783 and 8ba8b287
  - Box 6.1: vllm-env tests/test_flare_preview_argv.py read: the v0.4.1-image Qwen profile test
  - Box 6.2: ~/models/.cache/rebase-v0.4.1/build/serving-version.txt read: flare 0.4.1-r1
  - Box 6.3: ~/models/.cache/rebase-v0.4.1/gpu1/fused-rotation.log read: 61 passed, 2 deselected
  - Box 6.4: ~/models/.cache/rebase-v0.4.1/served/yarn-config.diff read: only factor, original_max_position_embeddings and rope_type differ
  - Box 7.1: recipes qualify/results/v0.4.1-r1/qwen-plan-fields.json read: config:preparation.force_moe_decode_a16
  - Box 7.2: recipes qualify/results/v0.4.1-r1/glimmer-plan-fields.json read: muse_glimmer_nvfp4
  - Box 7.3: ~/models/.cache/rebase-v0.4.1/window/final-status.json read: running, served name Qwen3.6
  - Box 8.1: grep -n rope-parameters README.md prints only lines 103 and 104
- Reachable: every new path is reached; no caller of a removed symbol survives. Chains (confirmed by opening each file):
  - `--recipe` is registered by `_add_preparation_base_arguments` (ignition/cli/__init__.py:41), read by `_prescan`, and passed to `resolve` at :340 (help) and :362 (parse), which checks it at ignition/registry.py:251.
  - `DraftModelParameters` (recipes hyperflare_recipes/parameters.py:464) is composed by qwen38/recipe.py:81, qwen38_dense/recipe.py:59 and muse_glimmer_nvfp4/recipe.py:26. Each recipe's `prepare` reads `plan.parameters.draft_model.folder`.
  - The restored `interpolated_frequencies` (components/rotary.py:141) is called by qwen38_dense/dspark_config.py:86. The dense YaRN path runs `rotary_frequencies` (decoder.py:540) and the ceiling check (bootstrap.py:280).
  - Console: `server_manager.py:1006-1008` calls `profile_recipe` and `probe_recipe`; docker.py:878 and :924 call `accepted_export_flags` and `refused_fields`; page.py:4241 schedules `_probe_flare_flags`.
  - Removed symbols with no surviving reference outside `openspec/` and prose: `SpeculativeMethod.max_draft_tokens`, `draft_head_quantizations`, `draft_files`, `Plan.draft_model`, `_check_draft_model`, `substitute_copies`.
- Tested: no checked box carries a `Verify:` clause, so every box records `no covering command`, and `--run-verify` ran nothing (`verify runs: 0 ran, 0 reused, 0 covered`). The task evidence cites CPU gates on both tips against upstream baselines (task 5.2), GPU 1 fused-rotation and FlashInfer runs (task 6.3), and served checks in one GPU-0 window (tasks 7.1–7.3). For the two audit fixes, tests that fail without the fix were added and run: recipes `tests/recipes/test_declarations.py -k elephant1` (2 passed; 1 failed without the fix), and console `tests/test_flare_editor.py` (108 passed; 2 failed without the fix).
- Optimal: no admissible finding: no `discovery:` line backs one, and the observations that remain are recorded as low items under Code review.
- Reused: every reuse claim is backed by an import.
  - Recipes: `from hyperflare_recipes.parameters import DraftModelParameters` in qwen38/recipe.py, qwen38_dense/recipe.py:33 and muse_glimmer_nvfp4/recipe.py:14.
  - Recipes: qwen38_dense/recipe.py:31 imports `Qwen38Checkpoint` and `inspect_replacement` from `hyperflare_recipes.recipes.qwen38.recipe`; qwen38_dense/bootstrap.py:49-50 import `serving_context` and `MAX_SCALED_CONTEXT`.
  - Recipes: elephant1/recipe.py:12 imports `NativeDenseActivationsParameters`. `interpolated_frequencies` equals `deploy:hyperflare_recipes/components/rotary.py` line for line.
  - Console: page.py:42 imports `accepted_export_flags`, `cached_image`, `checkpoint_architectures` and `probe_recipe` from `console.flare_params`. `probe_recipe` reuses the widened `_probe_help` (empty defaults keep the bare-help call) and the extracted `_store`.
  - Small glue that repeats a qwen38 shape: `Qwen38DenseParameters.to_dict` (5 lines, as `Qwen38Parameters.to_dict`), and the 6-line `PretrainedConfig` adapter around the shared Transformers `ROPE_INIT_FUNCTIONS["yarn"]` (qwen38_dense/decoder.py:84, as qwen38/attention.py:55-62). Both were judged trivial glue, not components. Sharing the adapter would also edit qwen38/attention.py, which task 4.1 keeps equal to upstream.
- Faithful: all three Stated Requirements are delivered.
  - Rebase to the latest 0.4.1 upstream commit as `0.4.1-r1`: tasks 1.1–8.1; core merge-base `9375d679`; serving image prints `flare 0.4.1-r1`.
  - "I use A16": task 6.1 sends `--force-moe-decode-a16`; task 7.1 records `force_moe_decode_a16` true in the served core.
  - "Retarget to tips": task 1.1 discovery; `T` = `9375d679`, `R2` = `72498d4a`.
  - Reverse trace: one unasked behavior change was found and fixed, Finding 1 (Elephant-1 `--prompt-logprobs`). The other behavior changes trace to design D3/D6 and task discoveries: `--recipe` on bench and debug-serve (D3), console refusals in place of silent drops (D6, discovery 103), and Elephant-1 native dense activations (discovery 66).
  - The console was merged into vllm-env `main` and the `localai` service restarted before close. This was the operator's recorded decision (handoff "Operator decisions"), so it is not a finding. The GPU-0 window ran on the operator's go as the pre-merge proof; tagging and publishing stay after close.
- Reviewed: two medium findings (1 and 2), both fixed in the change; 21 low; 7 NOT A DEFECT. Peer coverage: complete (11 calls, 65 file parts, all returned; quorum not achieved on calls p01, p02 and p08).
- Environment: `radflow-lint --doctor` exit 1. It warns that the omp trailer and tool-call hooks are absent in 24 checkouts, this worktree included, and notes that the engine stamp 2.2.0 cannot be checked offline. changed_files 0 (record budget). suite runs: 1 in 240 min, 0 deliberate re-runs, budget 3. verify runs: 0 ran, 0 reused, 0 covered. Peer-review server present.

## Evidence audited
- [1.1 Freeze the targets and the refs: fetch `upstream` in both forks an] — FORK.md:273 — "`backup/pre-rebase-20261128-*` tags." — no covering command
- [1.2 Record upstream baselines with no fork code under the scratch dire] — FORK.md:266 — "On both bases the CPU suites add no failing" — no covering command
- [1.3 Write the flag and setting inventory to `inventory.tsv` in the scr] — README.md:86 — "names the recipe that prepares a local checkpoint directory" — no covering command
- [2.1 Replay core from `B` onto `T` with a copy of `scripts/fork/rebase.] — FORK.md:255 — "Each fork was replayed once: 158 commits here" — no covering command
- [2.2 Replay recipes from `R1` onto `R2` the same way, leaving FlashInfe] — FORK.md:256 — "and 82 in the recipes fork (4 dropped)." — no covering command
- [3.1 Port the fork's preparation flags per design D3 and the task 1.3 i] — tests/cli/test_reproduction_arguments.py:83 — "def test_recipe_selects_the_parameters_a_directory_parses_with(directory):" — no covering command
- [3.2 Port the fork recipes and components onto `R2`'s declarations: Mus] — FORK.md:261 — "Glimmer, Elephant-1 and DSpark recipes declare `RecipeParameters`" — no covering command
- [4.1 Retire `patch/06`, `patch/07` and the attention-factor commit `87c] — README.md:103 — "**`patch/07-rope-parameters`** — added 2026-10-22, retired 2026-11-28" — no covering command
- [4.2 Adapt the dense recipe per the `rope-scaled-export` delta: `qwen38] — README.md:76 — "**YaRN context for the dense Qwen recipe** — added 2026-11-19, adapted 2026-11-28" — no covering command
- [5.1 Decide the FlashInfer pin: confirm the fork's eviction commit is n] — pyproject.toml:47 — "d0301ec6addaf5a7937131dea984a83d5644861b" — no covering command
- [5.2 Check what git merged silently and gate both results: every `ignit] — helios/src/scheduler/policy_tests.rs:148 — "atomic_spans: Vec::new()," — no covering command
- [5.3 Give every active patch of `README.md` a verdict on `T`/`R2` (kept] — README.md:22 — "Core patches: upstream `9375d679`." — no covering command
- [6.1 Change the console per design D6, in `~/LocalApps/vllm-env` with i] — FORK.md:269 — "The console sends the removed keys as export flags to images" — no covering command
- [6.2 Freeze the candidates and build the images with host memory watche] — README.md:13 — "Release name | `v0.4.1-r1`" — no covering command
- [6.3 Before the window, on GPU 1: FlashInfer's own GPU tests for the ke] — README.md:36 — "On the pinned revision `d0301ec6`, FlashInfer's tests for the kernel families" — no covering command
- [6.4 Prepare the served inputs: a checkpoint directory of `huginnfork/Q] — FORK.md:271 — "Qwen profile (from a YaRN checkpoint directory)" — no covering command
- [7.1 On the operator's go for one GPU-0 window, export and serve the Qw] — FORK.md:271 — "Muse Glimmer and Elephant-1 were exported on" — no covering command
- [7.2 In the same window, export Muse Glimmer from its task 6.4 profile ] — FORK.md:271 — "Muse Glimmer and Elephant-1 were exported on" — no covering command
- [7.3 In the same window, export Elephant-1 from its task 6.4 profile an] — README.md:63 — "gives 0.954 to the correct one" — no covering command
- [8.1 Write the records, prose per `.agents/skills/repo-prose/SKILL.md` ] — README.md:103 — "retired 2026-11-28 · Prepared (`ignition/cli`)" — no covering command

Each line cites the repository record of the box and quotes it. The external artifacts the auditor also opened and read are listed under Implemented.

No box was skipped (20 checked boxes, not more than 20).

## Findings
1. medium (blocking until fixed; fixed) — recipes `hyperflare_recipes/recipes/elephant1/recipe.py:58`. The port declared `Elephant1Parameters` with no `PromptLogprobsParameters` group, so `ignition export elephant-1-9b --prompt-logprobs` became a usage error. On `deploy` the universal flag reached `PreparationConfig(prompt_logprobs=plan.prompt_logprobs` (`deploy:hyperflare_recipes/recipes/elephant1/recipe.py:25`), and the bootstrap still builds scored prefill through `PromptScoring` (elephant1/bootstrap.py:139). No Stated Requirement, root cause or `discovery:` line covers the removal, so it was an unasked behavior change. Fixed in recipes 2d77785b: the group is declared, disabled by default. The new test `test_elephant1_prepares_scored_prefill_only_when_asked` fails without the fix. No Elephant-1 core with scored prefill graphs has been exported on this base; recipes docs/TODO.txt records that check.
   Dimension: Faithful
2. medium (fixed) — vllm-env `console/ui/models/page.py:2366` at 420e583. `_probe_flare_flags` re-rendered whenever recipes had been unread before the probe (`... or unread`). When `probe_recipe` records nothing because the help cannot be read (Docker unavailable, a timeout, or a checkpoint the recipe refuses at parse time), the re-render's guard at page.py:4241 schedules the same probe again. An open editor then spawns one `docker run` after another. Goal: an unreadable recipe help never re-schedules its own probe. Fixed in vllm-env 04c03b1 on branch `wt/rebase-forks-onto-upstream-v0-4-1`: `_flare_recipes_read` re-renders only for recipes whose flags were recorded. The other path, `server_manager.py:1008`, retries once per launch, which is bounded. The `main` checkout that the `localai` service runs is still at 420e583 and needs a fast-forward.
   Dimension: Reviewed
3. suggestion (advisory, armed graph) — `tasks.md` declares `owns: read-only` on tasks 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2, 6.1 and 6.2, yet each delivered commits. Examples: 3.1 is core 251e3b75 (ignition/cli/__init__.py) and recipes 0bf051d2; 6.1 is vllm-env e3221d6. Task 8.1 also delivered recipes `README.md` and `docs/TODO.txt`, outside its declared `owns:`. The graph is closed and no dispatch metadata is judged, so the record carries this as advisory only.
   Dimension: Implemented

## Code review
Review standard: 001ce8ddb3cf5aa072e28e2cc5bbab28ff39cdc0
Peer part: path=FORK.md part=1/1 blob=64528b911b84a621a60709cda2a6d566a069c9c6 status=returned reason=verdict returned in call p01
Peer part: path=README.md part=1/2 blob=91e47d93eebac7692c95cfda717e8d036b46eb9b status=returned reason=verdict returned in call p01
Peer part: path=README.md part=2/2 blob=91e47d93eebac7692c95cfda717e8d036b46eb9b status=returned reason=verdict returned in call p02
Peer part: path=docs/TODO.md part=1/1 blob=a5472f4449db762f3a4eb7b8f89ad2f868b33998 status=returned reason=verdict returned in call p03
Peer part: path=helios/src/frontend/images/conditioned.rs part=1/1 blob=753ef35874c5c2d2eae7fb4b70e5e5e15ccefaa6 status=returned reason=verdict returned in call p03
Peer part: path=helios/src/model/tests.rs part=1/1 blob=232b367f108ceb490b93fdde0a3ab20918e94fc5 status=returned reason=verdict returned in call p03
Peer part: path=helios/src/scheduler/policy_tests.rs part=1/1 blob=8a8b147a4c2af10ca5c92988a16954379d9ff79e status=returned reason=verdict returned in call p03
Peer part: path=ignition/cli/__init__.py part=1/1 blob=e2d4e09a76f9bda4361eeff1940166ac5856fa75 status=returned reason=verdict returned in call p03
Peer part: path=ignition/cli/help.py part=1/1 blob=f459792f897faf2a4d0f17cc0404d5e39072aeb8 status=returned reason=verdict returned in call p03
Peer part: path=ignition/cli/preparation.py part=1/1 blob=ff79920b8fbf6affab8d01abdc1cb1bcd47c2795 status=returned reason=verdict returned in call p03
Peer part: path=ignition/cli/serve.py part=1/1 blob=a705aeeaf307a19bd952ee502d7dcfcecb3bac53 status=returned reason=verdict returned in call p03
Peer part: path=ignition/declaration.py part=1/1 blob=d6bb2baa5d9b1da186f62e2a3b963fc092b5757c status=returned reason=verdict returned in call p03
Peer part: path=ignition/planning.py part=1/1 blob=41cc3f6b2b0a03403698f5e1790755c0f8ead403 status=returned reason=verdict returned in call p03
Peer part: path=ignition/preparation/rebuild_manifest.py part=1/1 blob=d7117baf8ec6b2fe0bcd22e6ab8f7945f01639fc status=returned reason=verdict returned in call p03
Peer part: path=pyproject.toml part=1/1 blob=3e02900691c9fd2affc01f2548dbb42a34b40708 status=returned reason=verdict returned in call p03
Peer part: path=tests/cli/test_reproduction_arguments.py part=1/1 blob=1f2b2fa2a7eb8b0d5596dd2c4f6ef014fe300f4d status=returned reason=verdict returned in call p04
Peer part: path=openspec/changes/rebase-forks-onto-upstream-v0-4-1/proposal.md part=1/1 blob=8da86cb6576d7f0e6002e0ac8111799069cdadb0 status=returned reason=verdict returned in call p04
Peer part: path=openspec/changes/rebase-forks-onto-upstream-v0-4-1/design.md part=1/1 blob=e1fc6148e06ee2ddbf288b05f8364d0ac43d0d46 status=returned reason=verdict returned in call p05
Peer part: path=openspec/changes/rebase-forks-onto-upstream-v0-4-1/specs/fork-base-move/spec.md part=1/1 blob=21be59fb37be133c5fd50891a7e333a1b688b6c5 status=returned reason=verdict returned in call p05
Peer part: path=openspec/changes/rebase-forks-onto-upstream-v0-4-1/specs/release-versioning/spec.md part=1/1 blob=6305213467e2344b8cdf3bc7d173eaa3fe9a8b07 status=returned reason=verdict returned in call p05
Peer part: path=openspec/changes/rebase-forks-onto-upstream-v0-4-1/specs/rope-scaled-export/spec.md part=1/1 blob=97dacd0ccf5d48e180b566dfe93623974cfe0183 status=returned reason=verdict returned in call p05
Peer part: path=hyperflare-recipes:README.md part=1/1 blob=1c65aefd80f2a6143331373104c1a681a6df352b status=returned reason=verdict returned in call p05
Peer part: path=hyperflare-recipes:docs/TODO.txt part=1/1 blob=defe9c696d8a7f67a42fb932a6a54b69c1b0c9c4 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/components/rotary.py part=1/1 blob=f45a4da7296eb7e487e91246baf65b11eb80d4e6 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/parameters.py part=1/1 blob=e7b5051bc46ed6e1c285d6b6d6449eb207b2ecd3 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/elephant1/bootstrap.py part=1/1 blob=5645e77f127a0875b353974f4be5716c5718098e status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/elephant1/recipe.py part=1/1 blob=d560f50927196be309a5857e2ee78651b7594667 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/muse_glimmer_nvfp4/attention.py part=1/1 blob=b1f225f87e1996784d7056da89df548aaaf2e35f status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/muse_glimmer_nvfp4/bootstrap.py part=1/1 blob=a63a5b64b19f65246ad0aa821b8eec7cab39c719 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/muse_glimmer_nvfp4/decoder.py part=1/1 blob=7e5ffab7102781411e6e3d01b3691237f2329e74 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/muse_glimmer_nvfp4/recipe.py part=1/1 blob=8f78cf83fb9f870f791bbdee7222fe8a91de12e1 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/qwen38/recipe.py part=1/1 blob=77e09920dfc3d8a164cc9eff7b4901004ca556d1 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/qwen38_dense/bootstrap.py part=1/1 blob=7eb83e531291e67cf06cfc78f69e541c30847505 status=returned reason=verdict returned in call p06
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/qwen38_dense/config.py part=1/1 blob=933eca5e3a952f2b02d6cf6e10e50016073f01d2 status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/qwen38_dense/decoder.py part=1/1 blob=be7cf314d2f5348454c7589b1285d50b11bb983b status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:hyperflare_recipes/recipes/qwen38_dense/recipe.py part=1/1 blob=52b98816778c9dadc38c26c6960dc25140354e9a status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:pyproject.toml part=1/1 blob=18c9969de9f94d985c325497b32f0ff21edde483 status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:qualify/results/v0.4.1-r1/elephant1-letters.json part=1/1 blob=61d74360ec59731e86ed338e6b21aa27412fd095 status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:qualify/results/v0.4.1-r1/glimmer-plan-fields.json part=1/1 blob=b30e9357c1cb291081a616cb5a31a18cc06ba46b status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:qualify/results/v0.4.1-r1/glimmer-served.json part=1/1 blob=1e6ecd5bb837d40d87184635c2634c4e2405fb28 status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:qualify/results/v0.4.1-r1/qwen-passkey/summary.json part=1/1 blob=3b8cf45422bd428692633484820bf0df360665a4 status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:qualify/results/v0.4.1-r1/qwen-plan-fields.json part=1/1 blob=05c054064c39da382f562dcaa1abb4ddbb252db3 status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:qualify/results/v0.4.1-r1/qwen-served.json part=1/1 blob=7e93f54059760268b14bb3614875456785ccbed3 status=returned reason=verdict returned in call p07
Peer part: path=hyperflare-recipes:tests/cli/test_draft_checkpoints.py part=1/1 blob=8a964e3489a4b6ef0c1652ae7946133ebc7095f3 status=returned reason=verdict returned in call p08
Peer part: path=hyperflare-recipes:tests/cli/test_models.py part=1/1 blob=c07717c8eaf2566ee1038b224d68a0b7cded9018 status=returned reason=verdict returned in call p08
Peer part: path=hyperflare-recipes:tests/cli/test_planning.py part=1/1 blob=90040a1790138d9cf3e9d7fb2d2de3875a33a145 status=returned reason=verdict returned in call p08
Peer part: path=hyperflare-recipes:tests/components/test_packed_speculation_cuda.py part=1/1 blob=d6db4c61419810239bfed9840f39cf9ae76bfe9e status=returned reason=verdict returned in call p08
Peer part: path=hyperflare-recipes:tests/components/test_parallel_draft_metadata.py part=1/1 blob=a95aa85ba9c6fe7591fdbffb8d4c7e3839e67c75 status=returned reason=verdict returned in call p08
Peer part: path=hyperflare-recipes:tests/components/test_rotary_interpolation.py part=1/1 blob=1b3923c8d91dcb1e0e934a07c61289f508ceaf5a status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:tests/recipes/muse_glimmer_nvfp4/test_config.py part=1/1 blob=917bd7453bbb906e4acfffa004fbca7405a3a603 status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:tests/recipes/muse_glimmer_nvfp4/test_preparation.py part=1/1 blob=56c79dc093292a8a94b93709151ab61a632419cb status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:tests/recipes/test_declarations.py part=1/1 blob=4ae03f8778926bdf36ca495b5cbbfe73384db37e status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:tests/recipes/test_qwen38_dense_dspark_layout.py part=1/1 blob=05778c767c5b41a838193b5a3820ac661b739810 status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:tests/recipes/test_qwen38_dense_norm_rope_and_terminal_prefill_cuda.py part=1/1 blob=872a4582999d8e7846a7ac4acb8b15f37a8214d3 status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:tests/recipes/test_qwen38_dense_rope_scaling.py part=1/1 blob=2939d9c05be835c355a4673527da5765dd701525 status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:tests/recipes/test_qwen38_dense_text_only.py part=1/1 blob=2f9593f50524dc611db1c5749b4af4450b7a1e6b status=returned reason=verdict returned in call p09
Peer part: path=hyperflare-recipes:uv.lock part=1/1 blob=58e724a75907ae7e0c8623897066b54b72b722c0 status=returned reason=verdict returned in call p09
Peer part: path=vllm-env:console/flare_params.py part=1/1 blob=c4c49d00cedaa7997a196d75c8f7b3eecf1fd6cb status=returned reason=verdict returned in call p10
Peer part: path=vllm-env:console/launchers/docker.py part=1/1 blob=0628daf537f2d66c7e2806c1658539c4e01cd107 status=returned reason=verdict returned in call p10
Peer part: path=vllm-env:console/server_manager.py part=1/1 blob=de3fcd22a8fe31c0c64511e4a959553c19ced9f9 status=returned reason=verdict returned in call p10
Peer part: path=vllm-env:console/ui/models/page.py part=1/1 blob=d116fb63a386ce4395ce41b7338b0da5c24831fa status=returned reason=verdict returned in call p10
Peer part: path=vllm-env:tests/test_flare_editor.py part=1/1 blob=d2d8c09d296cba5cf68e8caf132ad459141474f6 status=returned reason=verdict returned in call p10
Peer part: path=vllm-env:tests/test_flare_params.py part=1/1 blob=1af4a1b5c3b48a7bd9847f2c1e6e25337e7a48ca status=returned reason=verdict returned in call p10
Peer part: path=vllm-env:tests/test_flare_preview_argv.py part=1/1 blob=f7c5c62e67691f45469e02895e295efd4d16df9a status=returned reason=verdict returned in call p11
Peer part: path=vllm-env:tests/test_flare_server_manager.py part=1/1 blob=023fdadca3bb5586c31ec1c13f4448cd1bbf1fe4 status=returned reason=verdict returned in call p11
Peer coverage: complete

Call p01:
- Quorum: not achieved (weight 2/3, tier 2)
- Certainty: 0.567
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.9; local-ai-qllm (qLLM) — ok, agreement 0.8; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.6; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.2; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.5
Call p02:
- Quorum: not achieved (weight 1/3, tier 2)
- Certainty: 0.233
- Caller Agreement: not rated (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.7; local-ai-qllm (qLLM) — ok, agreement 0.6; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.4; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.15; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.45
Call p03:
- Quorum: achieved (weight 5/3, tier 2)
- Certainty: 0.85
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.8; local-ai-qllm (qLLM) — ok, agreement 0.85; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.2; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.15; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.9
Call p04:
- Quorum: achieved (weight 4/3, tier 2)
- Certainty: 0.775
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.8; local-ai-qllm (qLLM) — ok, agreement 0.5; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.05; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.35; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.75
Call p05:
- Quorum: achieved (weight 4/3, tier 2)
- Certainty: 0.7
- Caller Agreement: 0.05 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.7; local-ai-qllm (qLLM) — ok, agreement 0.55; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.4; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.15; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.7
Call p06:
- Quorum: achieved (weight 3/3, tier 2)
- Certainty: 0.8
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.5; local-ai-qllm (qLLM) — ok, agreement 0.6; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.2; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.1; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.8
Call p07:
- Quorum: achieved (weight 5/3, tier 2)
- Certainty: 0.817
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.85; local-ai-qllm (qLLM) — ok, agreement 0.8; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.15; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.05; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.8
Call p08:
- Quorum: not achieved (weight 1/3, tier 2)
- Certainty: 0.25
- Caller Agreement: 0.05 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.6; local-ai-qllm (qLLM) — ok, agreement 0.75; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.5; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.2; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.6
Call p09:
- Quorum: achieved (weight 5/3, tier 2)
- Certainty: 0.733
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.7; local-ai-qllm (qLLM) — ok, agreement 0.8; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.5; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.1; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.7
Call p10:
- Quorum: achieved (weight 4/3, tier 2)
- Certainty: 0.8
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.8; local-ai-qllm (qLLM) — ok, agreement 0.2; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.1; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.2; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.8
Call p11:
- Quorum: achieved (weight 3/3, tier 2)
- Certainty: 0.9
- Caller Agreement: 0.1 (caller answer was a placeholder; the figure measures nothing)
- Arbiter: not reported
- Sources: anthropic-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.35; local-ai-qllm (qLLM) — ok, agreement 0.05; google-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.5; deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.05; anthropic-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.9

Low findings (recorded, no action asked):
- Core `ignition/cli/__init__.py:265-272`: `--recipe=` with an empty value records an empty recipe name, and a bare `--recipe` before another flag takes that flag as its value. Argparse then reports the error.
- Core `pyproject.toml:47` and recipes `uv.lock`: FlashInfer, Ignition and Heliopause resolve from the Raydius forks pinned by commit. The fork already did this before the change (FlashInfer `675984cd`, Ignition at core fork commits).
- Core `tests/cli/test_reproduction_arguments.py`: `--ranks` and a non-default recipe parameter have no reproduction assertion, and `--compile-workers` stays in `NOT_REPRODUCED` with no stated reason.
- `proposal.md:18` groups `--recipe` with the recipe-specific flags it ports, while D3 keeps it a universal core flag; the assumption's "keeps a core flag" clause covers this.
- Recipes `qwen38_dense/bootstrap.py:280`: the context ceiling is checked after `ModelWeights.load`, so an oversized context fails after the weight load. qwen38 checks after loading too.
- Recipes `qwen38_dense/bootstrap.py:280`: the dense check omits qwen38's refusal of a rope-scaled context on SM103 (`qwen38/bootstrap.py:318-319`). Whether the dense recipe runs on SM103 is not established here.
- Recipes `elephant1/bootstrap.py:60`: `parameters` is typed `RecipeParameters` but `native_dense_activations` (:65-66) needs `Elephant1Parameters`. Only the recipe's own parameters reach it.
- Recipes `parameters.py:483`: Muse Glimmer passes `methods=(None,)` against a `tuple[str, ...]` annotation.
- Recipes `parameters.py:505`: reproduction records the draft folder by name, so two folders of one name are indistinguishable. This is the design's choice: a reproduction names no host path (task 3.1 discovery).
- Recipes `qwen38_dense/decoder.py:109`: the YaRN attention factor multiplies the tables on each forward; qwen38 scales precomputed tables once. Not measured, and the change made no fused-arithmetic edit.
- Recipes `components/rotary.py:157`: `interpolated_frequencies` clamps at `pairs - 1` where the other YaRN copies clamp at the rotary dimension minus one. For the DSpark draft configuration the boundary is 29, below both clamps.
- Recipes `components/rotary.py:172-180`: the YaRN ramp exists twice (upstream's inline `CompressedRotary` form and `interpolated_frequencies`). This was kept deliberately (task 3.2 discovery), and a test checks that they agree.
- Recipes `tests/recipes/test_declarations.py`: deleting `test_every_declared_rope_scaling_extends_its_recipe_context` leaves rope-scaling context checks only on `qwen38_dense`.
- Recipes `tests/recipes/muse_glimmer_nvfp4/test_config.py:100`: the `language_model_only` assertion became `vision.separable_encoder`, following upstream's declaration.
- Recipes `tests/recipes/test_qwen38_dense_rope_scaling.py`: exact `atol=0, rtol=0` comparisons with Transformers are brittle across Transformers releases.
- Recipes `image_concurrency` defaults moved from None to 0 in the ports; no caller reads None.
- Console `console/server_manager.py:1008`: a failed recipe probe retries on each launch (up to 120 s each). It is bounded by launches.
- Console `console/flare_params.py` (`probe_recipe`): the folder path is interpolated into one `-v` mount string. The path is an operator-owned model folder, argv is a list, and the container runs with `--network none` and a read-only mount.
- Console `console/flare_params.py:351-358`: image `65d2b127` lists no `--speculative-graph-budget`, so a profile on it that fills that key is refused. That image predates the key.
- Console `tests/test_flare_preview_argv.py`: the switch loop reads `export[index + 1]` without a bounds check, so a bare final switch would raise IndexError instead of an assertion.
- Removing the qwen38 and dense rope aliases leaves a generic unknown-model usage error with no migration hint; FORK.md and docs/TODO.md record the migration.

NOT A DEFECT (checked):
- `docs/TODO.md` says the Flash Next record keeps the draft folder's name. `DraftModelParameters.reproduction_args` still emits it (recipes `parameters.py:505`), and a recipe that composes the group accepts `--draft-model` from an older record.
- `helios/src/frontend/images/conditioned.rs`: the diff removed only a duplicated `Glm` and a duplicated `PatchMerge` entry; `PatchMerge` is still listed once at :374.
- Console gating of `image_concurrency`, `speculative_token_capacity` and `speculative_graph_budget` on pre-#545 images: their recorded bare help lists the flags, so `config_key_known` keeps the TOML key. Example: the record of image 0.3.2-r2 lists all three.
- Recipes `qwen38_dense/config.py:91` accepting `yarn` without `original_max_position_embeddings`: `serving_context` raises on it (`qwen38/checkpoint.py:134`) at bootstrap.py:280, before `PreparedDecoder` (:398). A directory is validated earlier by `inspect_replacement` (core `ignition/registry.py:207`).
- Console imports: `SimpleNamespace` is imported at page.py:31, and `flare_model_folder` is defined at docker.py:664.
- Core help with `--recipe` and a repository id: `resolve` raises the intended usage error (`ignition/registry.py:251`).
- Recipes README states the pin, served results and results folder as present facts, while design.md D7/D8 state the plan that produced them. The README is the present-state record.

## Advisory rules judged
- Stage decay: no. tasks.md has no `## Follow-ups` heading, no task was added after a verification record, and each `discovery:` line sits on the task that met it.
- Declined discoveries: n/a. No `discovery:` line is declined. The two "recorded, no code change" outcomes rest on an environment cause or an operator decision: the history-drafts collection failure (5.2) and the 13 FlashInfer test defects (6.3, operator decision 2026-11-28).
- Split-offs: no. The live vllm-env changes `flare-recipe-refusal-messages` (2026-11-02) and `fix-flare-package-fingerprint-invalidation` (2026-11-27) predate this change, and core and recipes hold no other live change.

## Live UI pass
skipped — unavailable: the console editor row was not reached. The models page at http://127.0.0.1:8081/ opened in playwright-cli and was captured (`/tmp/rv041/.playwright-cli/console-models.png`). Each snapshot reference expired before a click because the page's live log re-renders it, and the walkthrough stopped at 50 of its 90 seconds. design.md declares no UX section, so the editor change is covered by `tests/test_flare_editor.py` (108 passed). No design-detector line: the changed UI file `console/ui/models/page.py` has no scanned extension.
