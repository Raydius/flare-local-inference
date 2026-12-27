# Backport Muse Glimmer 1.5 runtime steering sidecar (PR #689) and prepare DUO export

Tier: 2
Type: feature

## Stated Requirements

- "let's move forward with the original plan of using the nvfp4 checkpoint, bf16 kv, and 15 mtp, with the added duo steer."
- "Recipes: backport PR #689 (2c2ef761df2530d0c4410e8523d28cf5924d3c30, head confirmed unmoved) as one self-contained commit. Resolve the conflicts in muse_glimmer/recipe.py and docs/model-preparation.md keeping our BF16 default, --draft-model, and 1M context; inspect the auto-merged docs/TODO.txt and .github/workflows/python-cpu.yml. pyproject.toml, uv.lock, and both pins stay unchanged."
- "Record the patch as temporary in both README Active patches tables, naming #689 and its removal at the next rebase after upstream merges it."
- "Targeted CPU tests: tests/recipes/test_muse_glimmer_steering.py and tests/recipes/test_muse_glimmer.py, in a GPU-less container. Expected 19 passed, 23 skipped."
- "Build local/flare-ignition:0.7.10-r2 with ~/LocalApps/vllm-env/build/flare-ignition/build.sh, passing the pinned core ref explicitly (aacb8a89b27ddac72511801be83ded9f54cbf0f2 <new recipes commit> 0.7.10-r2), because core deploy is ahead of the pin and the script refuses otherwise. Confirm ignition export for muse_glimmer in that image lists --steering-sidecar and still lists --draft-model. Check disk space first."
- "Download the sidecar (Hugging Face JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE, revision c0556d6c3e) to ~/models/JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE/steering/cobalt-muse-glimmer-lda-v2.safetensors; verify 3,096,284 bytes and SHA-256 7c825c077f3b28686b6e63b6f08de9fe8ba45c8b339bebc63b0ceace53aecd47; load it through the new image's own validation on CPU."
- "Write the ready-to-run export plan into the change: the live profile's settings with only the image and sidecar changed. Source profile 2026-12-23 Muse Glimmer 1.5 NVFP4 v0.7.10-r1 (id 2026-12-23-muse-glimmer-1.5-nvfp4-v0.7.10-r1-1798047575204, package gb202-tp1-202612241402). Its export argv: --max-concurrency 16 --verbose --prefill-chunk-size 4096 --mtp-draft-tokens 15 --speculative-token-capacity 128 --speculative-graph-budget 64 --autotune-effort default --draft-model /flare-draft, with BF16 KV from the recipe default. The new profile adds export:--steering-sidecar, a field the console already has. Leave the steering_scale default at 0.0, so steering is chosen per request. Include the post-export checks: scale 0.0 parity with the current build, active steering at 1.0, prefix-cache isolation, vision, DFlash2 acceptance at 0.0 and 1.0, and KV token count against 43,840 pages."
- Not included: stopping, restarting, or replacing any running container, using GPU 0, or running the export — "Do NOT stop, restart, or replace any running container, use GPU 0, or run the export. No task may depend on those; they are the follow-on step."
- Not included: editing or deleting the live BF16 profile, its package, or image `local/flare-ignition:0.7.10-r1` — "Do not edit or delete the BF16 profile, its package, or image 0.7.10-r1."
- Not included: upstream comments, Hugging Face uploads, image pushes, or release tags — "Publish nothing: no upstream comment, no Hugging Face upload, no image push. ... Cut no release tag."

## Why

The `muse_glimmer` recipe at `hyperflare-recipes` `deploy` (`bfa22a12a`) has no `--steering-sidecar` flag or runtime steering wiring, blocking private export of `meta-models/Muse-Glimmer-1.5-30B-NVFP4` with the Cobalt Flare Schema-v2 steering sidecar (`JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE`). Backporting upstream `local-inference-lab/hyperflare-recipes` PR #689 (`2c2ef761df2530d0c4410e8523d28cf5924d3c30`) onto the pinned `v0.7.10-r1` base delivers `--steering-sidecar` using the existing `components/steering.py` and Helios `core_parameters` runtime without forcing a two-fork rebase, FlashInfer pin bump, or protobuf regeneration.

## What Changes

- **Recipes fork (`~/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr`, branch `wt/glimmer-1-5-steering-sidecar-pr-238tlr` on `bfa22a12a`)**:
  - Backport upstream PR #689 (`2c2ef761df2530d0c4410e8523d28cf5924d3c30`) as one self-contained commit across 11 files (`hyperflare_recipes/recipes/muse_glimmer/{bootstrap,contract,decoder,recipe,weights}.py`, `.github/workflows/python-cpu.yml`, `docs/{TODO.txt,model-development.md,model-preparation.md,models/gemma4-and-muse.md}`, `tests/recipes/test_muse_glimmer_steering.py`), resolving the two mechanical conflicts in `recipe.py` and `docs/model-preparation.md` while keeping BF16 KV default, `--draft-model`, and 1M context, and leaving `pyproject.toml`, `uv.lock`, and both pins (`ignition@aacb8a89b`, `flashinfer@c0f8a318`) unchanged.
  - Record PR #689 as a temporary active patch in `hyperflare-recipes/README.md` in a separate second commit so the single PR #689 commit drops cleanly on the next rebase once upstream merges it.
  - Run targeted CPU tests (`tests/recipes/test_muse_glimmer_steering.py` and `tests/recipes/test_muse_glimmer.py`) inside a GPU-less container (expected `19 passed, 23 skipped`).
- **Core fork (`~/dev/flare-local-inference.worktrees/glimmer-steering-rebase-or-patch-h9oukd`, branch `wt/glimmer-steering-rebase-or-patch-h9oukd` on `e37879247`)**:
  - Record the temporary recipes patch for PR #689 in `README.md` under `Active patches`, naming its removal on the next rebase after upstream merges PR #689.
  - Carry the ready-to-run console export plan and post-export verification checklist in this change's `design.md` (and `export-plan.md` reference if kept in the change directory).
- **Host preparation artifacts (outside git trees, GPU-free)**:
  - Build `local/flare-ignition:0.7.10-r2` via `~/LocalApps/vllm-env/build/flare-ignition/build.sh aacb8a89b27ddac72511801be83ded9f54cbf0f2 <new recipes commit> 0.7.10-r2` after checking disk space, and confirm `ignition export muse-glimmer-1.5-30b-nvfp4 --help` lists both `--steering-sidecar` and `--draft-model`.
  - Download `steering/cobalt-muse-glimmer-lda-v2.safetensors` from `JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE@c0556d6c3e` to `~/models/JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE/steering/cobalt-muse-glimmer-lda-v2.safetensors`, verify `3,096,284` bytes and SHA-256 `7c825c077f3b28686b6e63b6f08de9fe8ba45c8b339bebc63b0ceace53aecd47`, and validate loading it on CPU inside `local/flare-ignition:0.7.10-r2`.

## Capabilities

### New Capabilities

- none (`skip_specs: true` in `.openspec.yaml`)

### Modified Capabilities

- none — this change temporarily backports open upstream PR #689 on the upstream `muse_glimmer` recipe until absorbed at the next fork rebase, without modifying the retired standalone `muse_glimmer_1_5_nvfp4` specification in `openspec/specs/muse-glimmer-serving/spec.md`.

## Impact

- **Core repository (`flare-local-inference`)**: `README.md` Active patches table only; zero Rust, protobuf, Helios, or `ignition` source edits.
- **Recipes repository (`hyperflare-recipes`)**: 12 files (11 from PR #689 + `README.md`); `pyproject.toml`, `uv.lock`, `ignition` pin (`aacb8a89b`), and FlashInfer pin (`c0f8a318`) remain untouched.
- **Local host artifacts**: new Docker image `local/flare-ignition:0.7.10-r2` and `3.1 MB` sidecar file under `~/models/JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE/steering/`; live container, GPU 0, profile `2026-12-23-muse-glimmer-1.5-nvfp4-v0.7.10-r1-1798047575204`, package `gb202-tp1-202612241402`, and image `local/flare-ignition:0.7.10-r1` remain untouched.

## Blast Radius

1. `README.md:72` — Active patches entry for `muse_glimmer` in `flare-local-inference`; add adjacent temporary Active patches entry naming recipes PR #689 and its removal at the next rebase after upstream merge.
2. `FORK.md:107` — governs two-repository branch pairing (`pyproject.toml` / `uv.lock` core SHA lock) and confirms core and recipes `deploy` branches land independently when no release tag is cut.
3. grepped `class MuseGlimmerParameters` across `~/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr` `hyperflare_recipes/recipes/muse_glimmer/recipe.py` (lines 88-100, 150-235) — 1 conflict hunk merging PR #689's `steering_sidecar` param, `validate()`, `pinned_steering_sidecar_sha256()`, and `manifest_parameters()` alongside the fork's `dtype="bf16"`, `draft_model: DraftModelParameters`, and `context=1_048_576`.
4. grepped `class ModelWeights`, `def prepare`, `class PreparedDecoder`, `class PreparationConfig` across `~/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr` `hyperflare_recipes/recipes/muse_glimmer/{weights,contract,decoder,bootstrap}.py` (`weights.py` line 38, `contract.py` line 50, `decoder.py` line 170, `bootstrap.py` line 71) — clean auto-merge of PR #689's `SteeringSidecarV2` loading, contract `core_parameters` binding, post-MLP block residual `project_subspace_steering` before DFlash2 context capture, and resume/checkpoint/weight-declaration wiring.
5. grepped `muse_glimmer` and `steering` across `~/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr` docs and CI (`docs/model-preparation.md` line 231, 1 conflict hunk; `docs/model-development.md` line 112, `docs/models/gemma4-and-muse.md` line 45, `docs/TODO.txt` line 372, `.github/workflows/python-cpu.yml` line 259, clean merges; new `tests/recipes/test_muse_glimmer_steering.py`; `README.md` line 36 Active patches row).
6. grepped `export:--steering-sidecar` and `steering_sidecar` across `~/LocalApps/vllm-env/console/` (`flare_params.py` lines 300, 518, 533; `flare_packages.py` lines 362-388; `launchers/docker.py` lines 716, 926-928, 1170-1177) — read-only confirmation that console fingerprinting, `~/models` resolution, and `/flare-sidecar/<filename>:ro` mounting already exist and require no console code changes.
7. grepped `locked` across `~/LocalApps/vllm-env/build/flare-ignition/build.sh` (lines 22-33) — confirms `build.sh` enforces exact equality between the recipes ref's `uv.lock` `ignition` SHA (`aacb8a89b27ddac72511801be83ded9f54cbf0f2`) and the `CORE_REF` argument, so `CORE_REF` must be passed explicitly.
8. `openspec/lessons.md:27` — consulted: `openspec/lessons.md#serve-from-the-operators-running-profile`, `openspec/lessons.md#a-replacement-core-keeps-the-replaced-profiles-capabilities`, `openspec/lessons.md#a-declared-cost-may-be-a-reservation-not-an-allocation`, `openspec/lessons.md#a-console-script-runs-again-in-spawned-workers`, `openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr`, and `openspec/lessons.md#rad-close-satisfies-repo-commit-msg-hook`.
