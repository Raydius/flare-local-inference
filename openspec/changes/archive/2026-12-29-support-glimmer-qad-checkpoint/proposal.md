# Support the original-el8 Muse Glimmer QAD checkpoint in both published layouts

Tier: 2
Type: feature

## Stated Requirements

- "You should do it now, I'm interested in making the original-el8 checkpoint the default" (the operator)
- "Support both layouts of original-el8/Muse-Glimmer-1.5-30B-NVFP4-MXFP8-QAD in the muse_glimmer recipe"
- "Backport upstream recipes PR #785 as one commit that names the PR and its head commit, to be dropped when upstream merges it. Leave #788 out."
- "A second small commit that accepts the new main layout (NVFP4 embeddings, per-tensor FP8 head) and rejects two-GPU preparation of that head with a clear error."
- "BF16 KV stays the default. No new kernels. Meta's checkpoint keeps the same plan and output."
- "The tests you listed, including the edited one. Rerun the #785 test that lacked a native module inside an image with the GPUs hidden."
- "The core fork gets only the README patch row and the openspec record."
- "When the targeted tests pass, build a test image with ~/LocalApps/vllm-env/build/flare-ignition/build.sh from committed refs, without a version tag."
- "Record in the tasks that landing waits for the rebase to land and for the operator's served check and approval."
- Not included: upstream PR #788 — "Leave #788 out."
- Not included: GPU tests, exports and serving in this run — "do not use the GPU, export or serve; list the GPU loader tests as not run"
- Not included: two-GPU preparation of the per-tensor FP8 head — "rejects two-GPU preparation of that head with a clear error"

## Why

The operator wants this checkpoint as the daily Glimmer model, and `ignition export` refuses it in under a second because it declares an FP8 KV cache. Upstream has open support for the older layout only; the author replaced that layout on `main` on 2026-12-28.

## What Changes

- **Recipes fork, commit 1:** upstream PR #785 at `7f3f575dceb2ed9fad72d72b1576e72700807969`: MXFP8 text attention, BF16 or MXFP8 embeddings and head, calibrated FP8 KV scales, and `--online-mxfp8`.
- **Recipes fork, commit 2:** NVFP4 embeddings, a per-tensor FP8 `lm_head` on one GPU, and an error naming the head when two GPUs are asked for.
- **Recipes fork, docs:** the README patch rows, the Glimmer family note and the checkpoint catalog.
- **Core fork:** one README patch row and this record. No Rust, protobuf or `ignition` source changes.
- **Host:** one preparation image without a version tag.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `muse-glimmer-serving`: adds one requirement for the QAD checkpoint. The existing requirements describe the retired standalone recipe and stay as they are.

## Impact

- `hyperflare_recipes/recipes/muse_glimmer/`, `hyperflare_recipes/components/window_attention.py`, their tests, docs and the CPU CI list, all in the recipes fork.
- Existing exported cores keep loading: no package format or runtime contract changes.

## Blast Radius

1. `ignition/preparation/quantization.py:80` — `quantized_layers` rejects a declared FP8 KV cache. Other recipes share it, so it stays unchanged and the recipe reads its own declaration.
2. `README.md:106` — the Active patches entry the new row sits beside.
3. `FORK.md:33` — the recipes fork's `deploy`, lock and release pairing, which decide how this lands.
4. grepped `quantized_layers|a16|W4A16` across the recipes fork's `hyperflare_recipes/recipes/muse_glimmer/` — `config.py`, `weights.py`, `attention.py`, `vision.py`, `dflash.py`, `decoder.py` and `recipe.py` assume Meta's layout.
5. grepped `tensor_fp8` across the recipes fork's `hyperflare_recipes/components/` — `weights.py` refuses padded rows; `vocabulary.py` and `prompt_logprobs.py` already accept the format.
6. grepped `stage_windows|commit_window` across the recipes fork — `components/window_attention.py` is shared with `ergo`, `ergo_parallax`, `muse_spark` and `mimo_v2`, whose calls must keep today's behaviour.
7. `openspec/lessons.md:26` — consulted: `serve-from-the-operators-running-profile`, `a-replacement-core-keeps-the-replaced-profiles-capabilities`, `rad-close-satisfies-repo-commit-msg-hook`.
