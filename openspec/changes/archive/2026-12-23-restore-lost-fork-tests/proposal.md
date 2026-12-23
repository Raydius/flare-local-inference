# Restore the fork tests the 0.7.10 rebase dropped

Tier: 2
Type: bug

## Stated Requirements

- "Restore the fork tests that the 0.7.10 rebase dropped, and repair the local patch/03 branch."
- "Restore that test code on top of upstream's current versions of the files, keeping every upstream test and line."
- "Port only what the new base requires (for example, upstream added video fields to some literals), and never weaken an assertion to make it pass."
- "Look for any other lost assertion, helper or import in those ranges"
- "Run just the restored tests, plus the other tests in those same modules."
- "Repair the LOCAL branch patch/03-context-and-chat-template. It sits at 054faa9d2 with conflict markers in flare-cli/src/main.rs; the clean rewritten commit was 67d380f69."
- "Check that this commit, or its equivalent, is in the linear `deploy` history before moving the branch, and first check that nothing else uses the branch."
- "Read what FORK.md says about pushing patch branches after a base move and report it; push no patch branch without the operator's approval."
- "STOP AND REPORT if a restored test fails because of the runtime code and not the port. That is a real bug that may need a new release, so the operator decides. Do not fix runtime code here."
- "Another session is changing scripts/fork/, FORK.md and the fork-base-move spec; leave those alone."
- "start no image build, no container and no whole-suite run, limit cargo's parallel jobs, and keep memory well under 14 GiB."

## Why

Four fork tests, and the closing assertions of a fifth, are missing from `deploy` and from the release `v0.7.10-r1`. They are the tests that prove the windowed image layout's load checks, its tensor packing and its Python settings validation. The lost assertions check that the MiMo image settings reject RGB values outside FP32 range. The runtime code they cover is present, so it currently ships without that proof.

## Root Cause

silent-failure: a conflict-resolving script used while replaying the fork onto `706fdae0f` cut the ends off three files, and nothing reported it. The loss is in the replayed commit `5581d99ed`, which the conflict log records as keeping both sides. The image build then failed on missing closing braces, and commit `993c2442e` added the braces back without the test bodies above them. The gate compared failing test ids, and a missing test produces none. The current files end at upstream's last test (helios/src/server/config.rs:2488, helios/src/frontend/images/packing.rs:1199) where the fork's tests used to follow.

## What Changes

- Three Rust tests, the helpers `windowed_config` and `pattern`, and one Python test return to the files they were cut from.
- The `bad_rgb` loop returns to the end of the existing test `test_image_processor_spec_rejects_unknown_profile_and_invalid_mimo_payload`.
- One literal in each of the two restored tests in `helios/src/server/config.rs` gains `video_feature_token: None`, a field upstream added.
- The local branch `patch/03-context-and-chat-template` moves from `054faa9d2` to `67d380f69`.
- No runtime code, release, tag or remote branch changes.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- none: tests return and no behavior changes, so `.openspec.yaml` sets `skip_specs: true`.

## Blast Radius

1. helios/src/server/config.rs:2488 — upstream's video test; the two lost tests (backup lines 2435 to 2786) return just before it, where they were cut
2. helios/src/frontend/images/packing.rs:1199 — upstream's Qwen packing test; the lost test and its two helpers (from backup line 1178) return just before it
3. tests/preparation/test_frontend_spec.py:116 — last kept line of the MiMo test; the `bad_rgb` loop (backup lines 117 to 130) and then the lost test (from backup line 133) return here
4. helios/src/model/contract.rs:868 — `video_feature_token`, the only field added to a type the lost tests construct
5. flare-cli/src/main.rs:1 — carries conflict markers at `054faa9d2` only; clean at `67d380f69` and in this tree
6. grepped '(fn|def) [a-z0-9_]+' across every `.rs` and `.py` file of `backup/pre-rebase-20261223-deploy` and of `deploy` — 22 names gone, 5 of them the fork's (items 1 to 3); upstream removed the other 17. A name comparison cannot see the `bad_rgb` loop, because its test still exists; item 7 covers that class
7. grepped each line the fork added on the old base across the same file in `deploy` — no further cut file; `ignition/cli/__init__.py` lost 11 lines to a planned rewrite, and `runtime_core_pb2.py` is regenerated

Lessons consulted: `clean-merge-silently-drops-fork-edits` (the same class of silent loss) and `a-rebase-tests-only-the-target-the-owner-named`.

## Impact

Only test modules change. No API, dependency, package format or served behavior is affected.
