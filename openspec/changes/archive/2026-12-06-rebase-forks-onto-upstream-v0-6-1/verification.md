<!-- Written by /rad-verify. Archive blocks while absent or FAIL. -->
# Verification — rebase-forks-onto-upstream-v0-6-1

## Verdict: PASS
Date: 2026-12-05
Tier: 3

## Findings
none

## Low notes

From the auditor's sweep (REVIEW_SWEEP: complete); none blocks the verdict.

- helios/src/model.rs:324 — `is_image_position` counted every position inside `data.spans` as an image position, and a marker-split prompt's two block spans cover the whole prompt, so scored prefill of a prompt holding the block-end marker returned null prompt logprobs and packed `-1` targets. The fork had carried this since `f69df6136`. The operator chose to fix it in this change: core `8f8a6b299` (task 8.1) reads the contract's marker; its test fails before and passes after the fix, and the repaired gate (task 8.2) adds no failing id. Elephant-1's decision read uses output `logprob_token_ids` and was not affected.
  Dimension: Reviewed
- helios/src/server/request.rs:434 — the comment and the commit message of the block-end anchor change claimed the block end survives "without budgeting the split" and "under any checkpoint_extra_work_fraction"; at a fraction of `0.0`, `budget_interior_anchor` (`helios/src/scheduler/checkpoints.rs:564`) still budgets it. The comment is corrected in core `3ebecdbe4`; the commit message of `7c15a9e04` is left as history.
  Dimension: Reviewed
- uv.lock (worktree root, untracked) — written by the first gate's unlocked `uv sync`; removed.
  Dimension: Reviewed
- recipes pyproject.toml:45 — the lock names core `ac1b5f670`, which is not on a remote until core is pushed after the operator's served report (design D10).
  Dimension: Faithful
- proposal.md and design.md named `v0.6.1-r1` in the release steps after the retargets; updated to `v0.6.2-r1`.
  Dimension: Faithful
- proposal.md Blast Radius entry 17 — the citation into `~/dev/flashinfer` parses to no tokens (lint warn only).
  Dimension: Reviewed
- Upstream has moved again (core `aecd3abcc`, recipes `695fd325`); the operator's second retarget named `de91bf16a` and `6c89721e`, so no retarget follows.
  Dimension: Faithful
- recipes `muse_glimmer_nvfp4/frontend.py:25` copies core's private `_expected` helper; justified by core's closed `IMAGE_PROFILES`, and its checks equal the pre-move core branch.
  Dimension: Reused

Checks behind the verdict: both new Helios tests fail before and pass after their fixes and pass in the final gate; the gate in `local/flare-ignition:a899c3d8-5409e0a1` adds no failing id over upstream `de91bf16a` / `6c89721e` in either fork; the repaired pair core `c76ccaca0` / recipes `cecab073` passes the same gate in `local/flare-ignition:c76ccaca-cecab073`, and the release image `local/flare-ignition:0.6.2-r1` is rebuilt from it; no secret candidate in either fork's delta.
