# Handoff — rebase-forks-onto-c55234cd

**Objective.** Move both Flare forks onto upstream `c55234cd` and prepare release `v0.7.2-r1`. Repos: core `~/dev/flare-local-inference` (this worktree), recipes `~/dev/hyperflare-recipes`, FlashInfer `~/dev/flashinfer`, image recipe `~/LocalApps/vllm-env/build/flare-ignition/`.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

**Stage.** Propose complete: `proposal.md`, `design.md`, `tasks.md` written; `specs` skipped by `skip_specs: true` in `.openspec.yaml`. Artifacts re-froze twice 2026-12-09 under task 1.1's move-ahead rule — final targets `T` = `86018cf1` (upstream v0.7.3 tip plus #803), `R2` = `8ce927aa`, `F` = `de3a55e7`, release `v0.7.3-r1` (owner re-goal after v0.7.3 shipped). 8 of 9 boxes ticked: both replays advanced conflict-free, the step-8 audit re-verified with zero defects, the four CPU pinning tests landed, the gate **passed** on the final pair (`3b64b4fd`/`79489930` incl. four suite-caught repair commits), all 13 README verdicts are in `verdicts.txt`, and the records commit landed (`304956e1` core, `6fcfd0c3` recipes with the image-uv re-lock). The release image `local/flare-ignition:0.7.3-r1` is built and label-verified.

**Next action.** The task 6.2 operator leg: the operator exports a profile from `local/flare-ignition:0.7.3-r1` and reports that it serves; then transcribe the operator-approval record, tick 6.2, and proceed to rad-simplify and rad-verify. `deploy` moves and `v0.7.3-r1` is tagged in both forks only after that report.

**Names.** `B` = core `de91bf16`, `T` = core `86018cf1`, `R1` = recipes `6c89721e`, `R2` = recipes `8ce927aa`, `F` = FlashInfer `de3a55e7`. Scratch `~/models/.cache/rebase-c55234cd/` (holds `refs.txt`, the replay logs, `step8.txt`, `enumerations.txt`, `fork-tests-before.txt`, the protoc proof; first-attempt gate logs under `stale-026d20da/`).

**State the artifacts do not carry.**

- This worktree is on branch `wt/rebase-forks-onto-c55234cd` at `947bf837`, equal to `deploy` (created by task 1.1); the recipes worktree `~/dev/hyperflare-recipes.worktrees/rebase-forks-onto-c55234cd` is on the same branch name at `dde75fb5`, created from `deploy`. Never commit on `deploy` or `main`.
- The change directory is untracked (`?? openspec/changes/rebase-forks-onto-c55234cd/`), written entirely by the propose session.
- The clone is `rerere.enabled=true`; task 1.1 moved its 32 `.git/rr-cache` entries into `.git/rr-cache-pre-20261209/` and left rerere on, per `FORK.md` step 6.
- The recipes clone has no worktree for this change; its `deploy` is `dde75fb5`, locked to core `c76ccaca`.

**Where the reasoning lives — read, do not re-derive.** `design.md`: D2 rerere; D3 per-file conflict policy (persisting-L2 drop as `e12eb2a5` superset with its duplicate test module, the `helios/src/server/request.rs:441` marker clause upstream does not absorb, `_supporting`'s new `overlays` positional, `FORK.md` step 7's protoc rule unrunnable as worded, five upstream `RequestSpec` literals lacking `atomic_spans`, eleven deleted docs to re-home); D5 the Elephant-1 NVFP4 guard and the steering retirement probe against recipes `458ff567`; D7 the two-directional collected-id gate, one image per baseline side, the `ignition/runtime_patches` import probe and `--include-ignored`; D8 the 13 verdicts and `README.md:34`'s `0x2d04` claim contradicted by `helios/src/core/naming.rs:103`. Both external review verdicts are recorded verbatim in `design.md`; no re-dispatch is owed.

**Holds.** None. Task 6.2 ends by handing `local/flare-ignition:0.7.2-r1` to the operator; `deploy` moves and the tag is cut only after the operator reports the exported cores serve. The agent starts no export, edits no console profile, runs no GPU work and no scheduling-simulator catalog.
