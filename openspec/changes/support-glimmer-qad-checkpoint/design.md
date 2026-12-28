# Design — support-glimmer-qad-checkpoint

## Approach

Three commits on the recipes branch `wt/glimmer-qad-checkpoint-support-ffiaa9` (base `2aeb18c1b`), and one on the core branch `wt/glimmer-qad-checkpoint` (base `24d103a06`).

1. **Backport of upstream PR #785** at `7f3f575dceb2ed9fad72d72b1576e72700807969`, squashed. The only hand edit is the import block of `muse_glimmer/recipe.py`, which keeps the fork's `DraftModelParameters` beside `OnlineMXFP8Parameters`. The next base move drops this commit once upstream merges the PR.
2. **The FP8-head layout and three corrections.**
   - `config.py` accepts an NVFP4 embedding table and a per-tensor FP8 `lm_head`.
   - `weights.py` loads that head without row padding, which the shared per-tensor FP8 loader does not support.
   - `recipe.py` counts the head at 33/32 byte per element and refuses more than one GPU while planning.
   - `--online-mxfp8` validation no longer refuses a rebuild, whose checkpoint record does not state the head format.
   - The manifest records `online_mxfp8` only when it is on, so existing Glimmer cores still match for weight reuse.
   - `docs/models/gemma4-and-muse.md` names BF16 as the fork's KV default.
3. **The recipes README patch rows.** Core gets one matching row and this record.

The FP8 head reuses `TensorFP8Weight` and `TensorFP8Projection`. The target, DFlash2, resume and prompt scoring already dispatch on that type, and all four use BF16 logits, which it requires.

## Decisions

- **Backport instead of a fork implementation:** upstream's PR covers the BF16-head layout, and a separate implementation would conflict with it at the next base move.
- **Corrections in the second commit, not the backport:** they survive when the backport is dropped.
- **KV stays BF16:** the model card reports a mean loss of 0.9429 with BF16 KV and 0.9463 with FP8 KV. The calibrated scales are loaded and used only for `--kv-cache-dtype fp8`.
- **One GPU for the FP8 head:** the second rank of a two-GPU split needs a padded vocabulary tail, which the per-tensor FP8 loader refuses.
- **No kernels:** the change selects existing b12x operations.

## Risks / Trade-offs

- [No GPU run has exercised either layout on SM120] → the GPU loader tests, the export and the served check stay open for the operator.
- [Steering directions were fitted on Meta's weights] → only the operator's served check can show whether they keep their effect.
- [The draft shares the FP8 head's calibrated input range, so clamped values could lower acceptance] → measure acceptance in the served check.
- [Closing this branch would land the unlanded base move] → landing is a separate operator task that waits for the move.

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

Reviewer points, condensed, with their numbers:
- 1, 2: Leave core `quantized_layers` unchanged and load the FP8 head through the existing `tensor_fp8` path — ACCEPTED: matches the draft — serves "Support both layouts"
- 3: `load_head` always passes `row_alignment=width`, which the shared loader refuses for `tensor_fp8`; omit it on one GPU and raise otherwise — ACCEPTED: matches the draft — serves "A second small commit"
- 4: The new embedding table needs only a wider declaration check — ACCEPTED: matches the draft; the published tensor headers show the three expected tensors — serves "A second small commit"
- 5: The Hub name now resolves to the FP8-head layout; name a local folder or a pinned revision — ACCEPTED: the docs name both revisions — serves "Support both layouts"
- 6, 7, 8: All four head consumers and both embedding consumers already accept the formats, with BF16 logits — ACCEPTED: a dispatch test covers the head — serves "Support both layouts"
- 9: `muse_spark` and `mimo_v2` also use the shared window functions — ACCEPTED: added to the Blast Radius — serves "No new kernels"
- 10: Count the packed FP8 head at 33/32 byte per element — ACCEPTED: the draft used 32/32; the packer adds a 1/32 scale plane — serves "Support both layouts"
- 11: `--online-mxfp8` validation refuses rebuilds — ACCEPTED: with a wider condition than suggested, because plan construction validates without the command name — serves "Support both layouts"
- 12: Match the whole checkpoint against three named layouts — REJECTED: not requested; every accepted module format has a loader, and the stricter rule would diverge from the PR
- 13: Keep both parameter groups in the conflict — ACCEPTED: matches the draft — serves "Backport upstream recipes PR #785"
- 14: The family note still calls FP8 the KV default — ACCEPTED: corrected in the second commit — serves "BF16 KV stays the default"
- 15: Test that KV scales reach every consumer under FP8 and none under BF16 — ACCEPTED: the pool type gate is tested on the CPU; the operator wiring needs the GPU tests — serves "BF16 KV stays the default"
- 16: Compare Meta's plan before and after, allowing only the two `online_mxfp8` manifest keys — ACCEPTED: with those keys written only when the option is on, so nothing differs — serves "BF16 KV stays the default"
- 17: Restore the original statement order in the scale-free window functions — REJECTED: the reads are pure, so the values cannot change, and the edit would diverge from the PR; a test compares the values with the original function instead
- 18: Refuse two GPUs during planning as well as in the loader — ACCEPTED: serves "A second small commit"
- 19, 20: Steering effect and draft acceptance need a GPU run — ACCEPTED: listed in the operator's served check — serves "Record in the tasks"
- 21: CPU tests cannot prove the FP8 head's numerics; check the shard headers — ACCEPTED: headers of revision `b65c2b737` read; the numerics stay with the GPU tests — serves "The tests you listed"
- 22: Prefer the FP8-head layout for speed and size — ACCEPTED: no code effect; the operator chooses — serves "Support both layouts"
