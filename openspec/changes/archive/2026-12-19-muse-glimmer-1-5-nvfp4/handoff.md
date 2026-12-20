# Handoff — muse-glimmer-1-5-nvfp4

**Objective.** Implement Tier 3 change `muse-glimmer-1-5-nvfp4`: a standalone Muse Glimmer 1.5 30B NVFP4 + W4A16 DFlash2 recipe superseding `muse_glimmer_nvfp4`, targeting a single 96 GB RTX PRO 6000 (SM120), plus core Helios frontend/Jinja/quantization updates.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Location & Stopping Point

- **Core worktree:** `/home/rjdollete/dev/flare-local-inference.worktrees/glimmer-1-5-qec-v8` (`wt/glimmer-1-5-qec-v8` @ `0764c18a0`; only untracked `openspec/changes/muse-glimmer-1-5-nvfp4/`).
- **Recipes clone:** `/home/rjdollete/dev/hyperflare-recipes` (`deploy` @ `b5c444c48`, clean — cut a `wt/muse-glimmer-1-5-nvfp4` worktree before editing recipes per `FORK.md`).
- **Stage:** Planning complete (`4/4` artifacts: `proposal.md`, `design.md`, `specs/muse-glimmer-serving/spec.md`, `tasks.md`; `radflow-lint` clean; `openspec validate --strict` passed). Zero code edited; `0/12` tasks done (`1.1`–`4.3`).

## Verified Facts & Environment State

- **Local checkpoints:** `/home/rjdollete/models/meta-models/Muse-Glimmer-1.5-30B-NVFP4` (`10be8b0a`, `total_size=17_401_429_896`, `chat_template.jinja` SHA-256 `ea996e9c9830d740c1527fbd51a3dd88ef2633bbfce9a6e969b2d617af5f5be3`) and `/home/rjdollete/models/meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant` (`29586efd`, `model.safetensors=1_870_223_840`).
- **Safetensors invariants verified on disk:** 0 `weight_scale_2` diffs across all 52 target layers' `[q,k,v,gate]` and `[gate,up]`, 0 `input_scale` diffs on `[gate,up]`; draft `q/k/v` and `gate/up` share `weight_scale_2` within each layer but differ across the 5 layers (`0.000171`..`0.000315`) with 0D shape `[]`.
- **Meta reference (`pytorch/executorch` @ `3c0b0e2a`, `dflash_loader.py:read_dflash_modelopt_config`):** Glimmer 1.5 drafter reads bare `lm_head` (`output_multiplier=1.0`, `final_logit_softcapping=None`); never apply target's `0.196116`/softcap.
- **Container & `b12x`:** `local/flare-ignition:0.7.7-r2` verified `paged_nvfp4.supports` and `paged_decode.supports` `True` for 32Q/2KV D=128 page=128 across `nvfp4_4o6k`/`fp8`/`bf16` global and `bf16`/`fp8` SWA-2048 at `w=1..16`. Run container tests with `--ulimit memlock=-1:-1 --shm-size 8g -m 14g` (`FORK.md`).

## Resume Prompt

```text
/rad-apply muse-glimmer-1-5-nvfp4

Read openspec/changes/muse-glimmer-1-5-nvfp4/handoff.md first, then proposal.md ## Stated Requirements, and execute tasks 1.1 through 4.2 in order (task 4.3 is Verify: operator). Work in /home/rjdollete/dev/flare-local-inference.worktrees/glimmer-1-5-qec-v8 for core tasks (1.1-1.3) and cut a wt/muse-glimmer-1-5-nvfp4 worktree from /home/rjdollete/dev/hyperflare-recipes for recipes tasks (2.1-4.2) per FORK.md.
```
