# Offer Muse Glimmer upstream as a runtime PR and a linked recipes PR

Tier: 3
<!-- The linter suggests Tier 2 from the 14 files it can see in this repository; the change also writes about 30 files in the recipes repository. -->
Type: feature

## Stated Requirements

- "What is necessary from this fork in order to support exporting the Glimmer package (as configured in previous profiles) properly?"
- "When I say "what is necessary" I mean what would need to be PR'd in order for someone to be able to export/run Glimmer with 1M context as I have it configured."
- "ok, yes I do want the el8 checkpoint, and I am open to best practices regarding the alias"
- "Regarding verification, we will be revisiting the recipe's attention, decoder, and vision models with Gemini-4-Carbon to satisfy the non-Claude requirement"

Assumed: "as I have it configured" is the console profile *2026-11-28 Flare Muse Glimmer c16 - v0.4.1-r1*: 16 sequences, 15 draft tokens, 128 packed rows, 4 images, prompt logprobs, the z-lab DFlash2 drafter.
Assumed: "someone" starts from unmodified upstream `main` in both repositories and exports by the alias, so the drafter comes from its pinned download.
Assumed: "best practices" is upstream's own alias precedent: the NVIDIA-published checkpoint keeps the plain alias and a second checkpoint of the same model takes a suffix naming what sets it apart (`qwen3.8-27b` and `qwen3.8-27b-qad`, `glm-5.3-flash` and `glm-5.3-flash-nvfp4`, `kimi-k3` and `kimi-k3-mxfp4-csf`). The PR recipe takes `muse-glimmer-30b-w4a4`, for its 4-bit weights and activations; the fork's alias stays `muse-glimmer-30b-nvfp4` until its next base move.
Assumed: the fork's `deploy` branches and its served Glimmer core stay as they are; the fork adopts the upstream form at its next base move.

## Why

An outside user cannot export or serve Muse Glimmer from upstream today.
PR #229 holds the work, but 73% of its diff sits in directories upstream deleted on 2026-11-22, and the recipe has no PR in the recipes repository.
The 2026-11-24 triage asked for the split, and the 2026-11-26 review lists what else stops a merge.

## What Changes

- A new PR in `local-inference-lab/hyperflare-recipes` carries the `muse_glimmer_nvfp4` recipe, its reference, its tests, and the shared-component changes it reads, on the recipes upstream tip.
- PR #229 in `NVIDIA/hyperflare-inference` is rewritten on the core upstream tip to carry only runtime files: the Protobuf image profile, the Helios image frontend, and the image-settings check.
- The window-ordered patch layout gets its own `ImageLayoutKind`, so text-graph input packing no longer reads the image-preparation enum.
- Helios keeps reading version-1 prepared-image records, and validates cached window data by value.
- The ModelOpt NVFP4 parser moves from the core to the recipes repository beside its two callers; it checks weights only, and Glimmer's own configuration loader checks input activations.
- The recipe's review findings are answered on the PR branch: the bootstrap context default reads the recipe declaration, the sampling-default prose stands on its own, and the `auxiliary` declaration and the private draft configuration stay with the reason written beside each.
- A core is exported and served from the two PR heads on the RTX PRO 6000 at 16 sequences: one text request, one image request, and passkey retrieval at 1M tokens at three depths.
- The PR recipe registers the alias `muse-glimmer-30b-w4a4`, so it no longer collides with PR #192's `muse-glimmer-30b-nvfp4`; the PR descriptions state the evidence by its source.
- Each Glimmer recipe file's prior authoring models are recorded, and the recipe's `attention.py`, `decoder.py` and `vision.py` modules are revisited and re-authored with Gemini-4-Carbon to satisfy principle 14 of `docs/design-review.md` as widened in v0.5.0 (`44f59df5`, `cd289546`).
- The fork's README patch note for Glimmer names both PRs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `upstream-contribution-branch`: gains two requirements: a patch that spans both repositories is offered as two linked PRs with evidence from the two heads together, and text-graph input packing is selected by image layout alone.

## Impact

- Upstream `NVIDIA/hyperflare-inference`: PR #229 force-pushed with lease to a new head; description and one review-reply comment.
- Upstream `local-inference-lab/hyperflare-recipes`: one new PR from `Raydius:pr/muse-glimmer-nvfp4`, with `attention.py`, `decoder.py` and `vision.py` re-authored by Gemini-4-Carbon under principle 14.
- Fork files on `deploy`: `README.md` only. No fork code changes.
- Hosts: GPU 0 (RTX PRO 6000) on ProArt for one window after the Gemini-4-Carbon re-authoring and CPU baseline pass: export of about two hours, then serving checks of about 35 minutes.
- A Glimmer core exported from the PR heads records the new layout kind; the fork's served core `gb202-tp1-202611290956` is not touched and is not readable as that layout.

## Blast Radius

1. helios/proto/runtime_core.proto:470 — `MUSE_GLIMMER_IMAGE_PREPARATION = 11`; carried, and the new layout kind is added to `ImageLayoutKind` beside it
2. helios/proto/runtime_core.proto:613 — `MuseGlimmerImageSettings`; carried
3. helios/src/frontend/images/packing.rs:100 — `Bracketed` dispatch on `image_preparation == MuseGlimmer`; replaced by a match on the new layout kind
4. helios/src/frontend/images/packing.rs:69 — window and reverse-index tensor layouts keyed on `Bracketed`; re-keyed to the new layout kind
5. helios/src/frontend/images/record.rs:116 — reader accepts only `FLAREIMG\x02`; gains the version-1 arm
6. helios/src/frontend/images/conditioned.rs:244 — cached window data compared by length; compared by value
7. helios/src/frontend/images/muse_glimmer.rs:1 — the Glimmer image processor; carried
8. helios/src/frontend/images/mod.rs:310 — `ImageSettings::MuseGlimmer` and its profile arms; carried
9. helios/src/model/contract.rs:69 — contract enums; gains the new layout kind
10. helios/src/runtime_core/describe.rs:454 — profile description; carried
11. helios/src/runtime_core/protobuf.rs:178 — settings decode; carried
12. ignition/preparation/frontend.py:151 — `muse_glimmer` image-settings check; carried
13. ignition/preparation/quantization.py:18 — `modelopt_nvfp4_layers`; leaves the runtime PR and lands in the recipes PR
14. ignition/preparation/runtime_core_pb2.py:1 — regenerated from the merged schema
15. README.md:61 — the fork's Glimmer patch note; names both PRs
16. openspec/specs/upstream-contribution-branch/spec.md:1 — gains the linked-PR requirement
17. grepped `git diff --stat upstream/main..deploy -- hyperflare_recipes/recipes/muse_glimmer_nvfp4` across the recipes fork — 15 files, 1,669 lines; carried with the review fixes in `bootstrap.py`, `decoder.py`, `draft_config.py`, `recipe.py`
18. grepped `vision=|patch=` across the recipes fork's `hyperflare_recipes/recipes/muse_spark/contract.py` and `frontend.py` — optional `vision=`, `frontend=`, `patch=` arguments; carried
19. grepped `git diff $(git merge-base deploy upstream/main)..deploy` across the recipes fork's `hyperflare_recipes/components/` — seven files changed, none by a hunk Glimmer reads (DSpark, Elephant-1, YaRN, the retired first-party drafter); nothing carried
20. grepped `config_groups` across `upstream/main` of the recipes repository — the Gemma 4 recipe configuration holds the private parser; second caller of the moved parser
21. grepped `muse_glimmer_nvfp4` across the recipes fork's `hyperflare_recipes/recipes/__init__.py` and `pyproject.toml` — registration and the assets line
22. grepped `muse_glimmer|Muse Glimmer` across the recipes fork's `hyperflare_recipes/reference`, `tests` and `docs` — `reference/muse_glimmer.py`, nine files under `tests/recipes/muse_glimmer_nvfp4/`, `tests/frontend/test_muse_glimmer.py`, the Muse Glimmer 30B section of its `docs/model-preparation.md`; carried
23. grepped `MuseGlimmer|muse_glimmer` across `helios/src` and `ignition/` — the named sites above; unnamed sites are entries 26 to 31
24. grepped `total_size` in `upstream/main:ignition/preparation/checkpoint.py` — upstream accepts a declared size at or above the payload sum, so the fork's widening has no hunk to carry
25. grepped `DraftModelParameters` across the recipes fork — fork-only group; the PR recipe omits it and downloads the pinned drafter
26. helios/src/model/prompt.rs:53 — prompt expansion matches on the layout kind; gains the `Windowed` arm
27. helios/src/frontend/images/patch_merge.rs:1 — `bracketed_prompt` is extracted here and the Glimmer processor calls it; carried
28. helios/src/frontend/images/resize.rs:1 — `resize::lanczos` and the `Filter` change in the shared resampler; carried and named in the PR body
29. helios/src/frontend/images/deepseek4.rs:1 — one of six `ProcessedImages` literal sites that gain the two window fields, with `layouts/bracketed.rs`, `moonvit.rs`, `patches.rs`, `radio.rs`, `step.rs`
30. helios/src/model/tests.rs:1 — a seventh literal site; re-authored on upstream's text
31. helios/src/model/packing.rs:92 — validates every image binding through `tensor_layout` at core load; read, not changed
32. grepped `history_drafts|speculative_proposal_source` in `upstream/main:helios/src/model.rs` — no hits; the packing test fixture drops both fields
33. grepped `\.auxiliary` in `upstream/main` of the recipes repository — the shared `paged_generation` (line 63) and `parallel_draft` (line 125) components read the decoder's declaration, so it stays
34. grepped `output_multiplier` in `upstream/main` of the recipes repository — the shared `DFlash2Config.from_dict` requires 1.0 and Glimmer's drafter declares 0.196, so the private class stays, as Muse Spark's does
35. grepped `input_activations` across the recipes fork — the fork's shared parser requires them, against the main spec `muse-glimmer-serving` ("Gemma 4 weights-only configuration parses"); the PR branch follows the spec
36. grepped `reference.qwen38_dflash2|DraftModelParameters|long_context_passkey` across the recipes fork's Glimmer tests and docs — three fork-only references the PR branch drops or inlines
