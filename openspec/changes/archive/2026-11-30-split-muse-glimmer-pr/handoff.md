# Handoff — `split-muse-glimmer-pr`

Split PR #229 into a runtime PR (`NVIDIA/hyperflare-inference`, `pr/muse-glimmer`) and a linked recipes PR (`local-inference-lab/hyperflare-recipes`, `pr/muse-glimmer-nvfp4`) from `/home/rjdollete/dev/flare-local-inference`.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Stage and stopping point

- Stage: `rad-apply` (`10/14` tasks checked in `tasks.md`; `4.2`, `5.1`, `5.2`, `5.3` open).
- Task `4.2` pre-GPU steps are complete on disk, committed locally, and built into Docker, but **unverified on GPU 0**:
  - `core` (`/home/rjdollete/models/.cache/glimmer-split/core`): `pr/muse-glimmer` at `08b3134a89886dfeaf3541a99796429aa2cb2561` on `0a8c20f4443229d2292853f9477886911e5f00c6`.
  - `recipes` (`/home/rjdollete/models/.cache/glimmer-split/recipes`): `pr/muse-glimmer-nvfp4` at `8897d9ba766049d5b20ae674296a3be54932ff77` on `18c9055ed5d9871373c366d8c2b8e9f3070d5f3c` (`attention.py`, `decoder.py`, `vision.py` clean-room authored by Gemini 4 Carbon; provenance in `evidence/authorship-decision.md`).
  - Local build-only branch in `/home/rjdollete/dev/hyperflare-recipes` (**never push**): `test/glimmer-split` at `e758d76641484af6c6412581ec37b013149efd1c`.
  - Image: `local/flare-ignition:08b3134a-e758d766` (`sha256:1e879befe2b43618270cee6602dcae210c78b9c00b0179ba1fda3213275b04ee`; `flashinfer-gdn-head-ratio.patch` applied cleanly to FlashInfer `86c9f67a`).
- Nothing has been pushed or posted. On `deploy`, only `openspec/lessons.md` and `openspec/changes/split-muse-glimmer-pr/` are modified/untracked.
- **Hold:** the operator has not yet answered whether GPU 0 is free for task `4.2`'s console-only export and 1M-token passkey window (~2h35m).

## Environment and constraints

- Principle 14 (`docs/design-review.md` line 124): if `4.2` surfaces a recipe defect in `attention.py`, `decoder.py`, or `vision.py`, edit without Claude models or Claude-generated optimization code, rerun `4.1` for the touched scope, and rebuild `test/glimmer-split` and `local/flare-ignition`.
- Cached CPU test tooling (if `4.1` reruns): `/home/rjdollete/models/.cache/glimmer-split/venv-{base,branch}`, `PROTOC=/home/rjdollete/models/.cache/protoc-36.1/bin/protoc`, `CARGO_TARGET_DIR=/home/rjdollete/models/.cache/glimmer-split/cargo-target` (`touch helios/build.rs` when switching between `core-base` and `core`), `OPENSSL_DIR=/home/rjdollete/models/.cache/glimmer-split/openssl-shim`, `UV_LINK_MODE=copy`, `FLARE_TEST_TEMPLATE_DIR=/home/rjdollete/models/.cache/glimmer-split/templates`.

## Resume prompt

```
/rad-apply split-muse-glimmer-pr

Read `openspec/changes/split-muse-glimmer-pr/handoff.md` first, recheck git/worktree and `local/flare-ignition:08b3134a-e758d766` state, and unless I state in this message that GPU 0 is free, ask once whether GPU 0 is free before launching the console profile export, text/image requests, and 1M-token passkey check to finish task `4.2` (then continue into `5.1` and pause for publish approval in `5.2`).
```
