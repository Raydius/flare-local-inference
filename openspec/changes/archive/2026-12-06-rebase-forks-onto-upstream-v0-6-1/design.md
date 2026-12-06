# Design — rebase-forks-onto-upstream-v0-6-1

## Approach

### Names used below

- `B` = core `e85019b9`, the base `deploy` sits on; `T` = core `f46a99220`, the target (`v0.6.1`, `upstream/main` on 2026-12-04).
- `R1` = recipes `b0022165`, the recipes fork's base; `R2` = recipes `a4f44d5e`, its target.
- `F0` = FlashInfer `15153084`, the fork's pin (upstream `e34540cc` plus the eviction commit); `F` = FlashInfer `3c5c7b14`, the revision `T`'s `pyproject.toml` pins.
- Scratch directory: `~/models/.cache/rebase-v0.6.1/` (trees, baselines, logs; never `/tmp`, which Docker cannot mount).
- Branch: `wt/rebase-forks-onto-upstream-v0-6-1` in each fork. Core uses this worktree (`~/dev/flare-local-inference.worktrees/rebase-lenci-`, branch renamed from `wt/rebase-lenci-`). Recipes uses a new worktree, `~/dev/hyperflare-recipes.worktrees/rebase-forks-onto-upstream-v0-6-1`.

### Shape of the range

- `B..T` renames or deletes no path, and `R1..R2` deletes only `glm53/kda_recovery.py`, which no fork commit changes. Each fork replays in one pass, and `FORK.md` step 4's split replay does not apply.
- Core conflicts concentrate in `helios/src` (scheduler, model contract, `runtime_core`), where upstream added AsyncTransfer (#711), KV codec batching (#709, #729), admission validation (#621) and grammar changes. In `ignition/`, the conflicts fall where `0fca99380` moved image specs to recipes (`preparation/frontend.py`, `registry.py`).
- Recipes conflicts concentrate in `qwen38/` and the shared draft and Gated DeltaNet components, which #154 (hybrid geometry parameterized) and #155 (Qwen38 prefill) rewrote. The fork's DFlash2 `--draft-model` path, Elephant-1 and DSpark sit on that code.
- Proto: the fork's numbers 11 (`ImagePreparationKind`, `ImageSettings.profile`, `FrontendContract.block_end_marker`) are still free on `T`, so the merged proto keeps them unchanged.

### Sequence (`FORK.md` steps)

1. Step 1–2: fetch; if upstream moved past `T` or `R2`, retarget and revise these artifacts first. Freeze `T`, `R2` and `F`, create the branches, and tag `deploy`, every `patch/NN` and `base/current` in both forks as `backup/pre-rebase-20261204-*`. Move aside any `rr-cache` entry from an unverified move.
2. Step 5–7, core: replay `B..wt` onto `T` with `diff3`, `rerere` and `merge.renameLimit` set. Resolve each conflict to upstream's structure, regenerate `runtime_core_pb2.py` with the `protoc` release its header names, and log one line per conflicted commit.
3. Step 5–7, recipes: replay `R1..wt` onto `R2` the same way, with FlashInfer and `uv.lock` left at upstream's form. Then name `ignition` at the core tip and `uv lock` with the image's uv (D5).
4. Step 8: check imports, unchanged-file equality, `git range-diff` and the upstream enumerations each patch extends.
5. Pin (D4), then the recipes lock on the final core commit. Then step 9: build `local/flare-ignition:<core8>-<recipes8>`, run step 3's baseline on `T` and `R2` in it, then the gate on the replayed pair. The gate must add no failing test id.
6. Step 10: give each active patch a verdict with a probe that fails on unpatched upstream, and run `NO_PUSH=1 scripts/fork/sync.sh` in each clone.
7. Step 11: build the release image (`local/flare-ignition:0.6.2-r1` after the retargets of R1–R5) from the gated pair, hand its tag to the operator and stop.
8. Step 12: record the move in `base/current`, backup tags, `README.md` and `docs/TODO.md`.

### Decisions

**D1 — Target is upstream `main`, frozen by commit at task 1.1.** If upstream moves between this proposal and task 1.1, the move takes the new tip and the artifacts are revised first. The release name follows the newest upstream tag that is an ancestor of the frozen target.

**D2 — Conflicts resolve to upstream's structure; the fork's behavior is carried, not redesigned.** A fork commit that no longer fits is adapted inside the replay, at the commit that introduced it. A fork commit that upstream supersedes is dropped and logged with the superseding commit. The two implementations are compared file by file before the drop, as step 7 requires.

**D3 — Muse Glimmer follows upstream's image-spec move, on the MiniMax M3 pattern.** `T`'s `prepare_frontend` takes `image_spec` and validates against a closed `IMAGE_PROFILES` set (`f46a99220:ignition/preparation/frontend.py:26-37`, `:263`). Glimmer's `frontend.py:28` still passes `image_profile="muse_glimmer"`, so it would raise `TypeError` with no replay conflict. Glimmer writes its own `settings["image"] = {"muse_glimmer": {...}}`, as upstream's `minimax_m3/frontend.py` does. The fork's Glimmer branch in core `frontend.py` leaves, and core keeps only the proto, Helios and the regenerated `runtime_core_pb2.py`. Its proto numbers stay 11, so cores exported on `v0.5.0-r1` keep loading. A CPU test asserts Glimmer's image settings before step 9. Upstream's `muse_spark` changes (#131, #147) are taken whole, and Glimmer adopts #147's KV `codec_layout` declaration.

**D4 — The FlashInfer pin is selected on `F`.** `T`'s `pyproject.toml` pins `F` = `3c5c7b14`, which descends from `R2`'s locked `5a8ceed8`. `F` is the RoCE half of core `3222a51fc`, and uv takes `ignition`'s source into the recipes lock. The fork's eviction cases run on unmodified `F`. If they all pass, the pin and the eviction commit retire. If one fails, the eviction commit is cherry-picked onto `F` as `evict-planned-jits-3c5c7b14` and pushed to `Raydius/flashinfer` before step 9. FlashInfer #199 (`886a1a91`, inside `F`) carries hunks matching the eviction commit, so the comparison covers its added cases too. uv records the revision that `ignition` pins, so the recipes fork's own FlashInfer line (`deploy:pyproject.toml:32`) is set to the same revision. `flashinfer-gdn-head-ratio.patch` is dry-run on the selected revision; the image build fails if it does not apply.

**D5 — The recipes lock is written with the image's uv.** The lock uses the uv the image installs, extracted from the last image, not the host's uv. The core URL is redirected to the local clone with `GIT_CONFIG_*` `insteadOf` for that command only.

**D6 — Elephant-1 and the Gated DeltaNet patch are judged against #154 and `F`.** Recipes `0708b36c` (#154) gives `gated_delta.py` `key_heads` and `value_heads`, so Elephant-1's buffer sizing resolves onto those parameters. FlashInfer `adb09a827` (#215), inside `F` and absent from `e34540cc`, accepts a 2:1 head ratio and touches 7 of the 8 files `flashinfer-gdn-head-ratio.patch` changes. The patch is dry-run against `F` before the first image build. If upstream's operators pass the patch's probe, it retires with `adb09a827` as the superseding commit, and its file leaves the image recipe before the build. The fork's `gated_delta.py` hunk carries two things: head counts, which #154 supersedes, and a guard that keeps NVFP4 weights off the parallel projection path (`deploy:hyperflare_recipes/components/gated_delta.py:358`). The replay keeps the guard on `R2`'s parameterized code.

**D7 — Every test runs at the target, in the image built from the commits under test.** The baseline (`T`, and `R2` against `T`) and the gate both run in the step 9 image. Before each run, the image's `org.opencontainers.image.revision` label and the tree's `HEAD` are checked. Containers are CPU-only, with `--ulimit memlock=-1:-1`, `--shm-size 8g` and `--memory 14g`.

**D8 — Every fork commit gets a disposition.** Recipes `4fc8d402` (short-conv getter) is dropped as superseded by `a4f44d5e:hyperflare_recipes/components/gdn_recovery.py:31-37`. Recipes `fe18f3dc` (steering sidecar for `core_parameters`) has no README row; it gets one and a verdict against core `624c6e437`'s admission validation. The fork's `docs/TODO.txt` → `docs/TODO.md` rename takes upstream's 40 new lines.

**D9 — `rerere` starts empty of the last move's entries.** The 17 `.git/rr-cache` entries from 2026-11-30 belong to the `v0.5.0-r1` move, whose step 11 served checks are still open in `docs/TODO.md:19`. They move to `.git/rr-cache-v0.5.0-20261130/` before the replay.

**D10 — The change ends at the hand-off.** The operator chooses, names and runs the exports and served checks. `deploy` moves and `v0.6.2-r1` is tagged only after the operator reports that the exported cores serve, outside this change's tasks.

### Retarget to `v0.6.2` (2026-12-05)

The operator chose upstream `main` tip after the `v0.6.1` move had finished: `T2` = core `21a18ffb2` (`v0.6.2` + #743), `R3` = recipes `c986b166`, `F2` = FlashInfer `01e963d0`, which upstream recipes locks and now forces over core's pin.

- **R1 — Replay the replayed stacks.** Core `c9196d62d` replays from `f46a99220` onto `T2` and recipes `50c961dd` from `a4f44d5e` onto `R3`, so every resolution and fix of the `v0.6.1` replay carries; `rerere` stays off.
- **R2 — Upstream's row-shard packing stays upstream's.** The qwen38 conflicts with #158 (`c371dda8`) resolve by taking upstream's AllGather packing and shared-expert overlap unchanged and re-attaching the fork's steering and DFlash2 code at the points it already hooks. If carrying steering would require changing the overlapped region itself, the replay stops for the operator: AGENTS.md bars this model from changing stream overlap.
- **R3 — FlashInfer follows upstream recipes.** The recipes fork names FlashInfer at `F2` beside upstream's `override-dependencies`; core keeps `T2`'s own pin line. The fork carries no FlashInfer change, so no case selection is needed; the Gated DeltaNet 2:1 support of `3c5c7b14` is in `F2`.
- **R4 — Every check reruns at `T2`/`R3`.** Baseline and gate in an image built from the replayed pair, verdicts against `T2`/`R3`, records naming `v0.6.2-r1`, release image `local/flare-ignition:0.6.2-r1`. `local/flare-ignition:0.6.1-r1` is kept and not handed over.

- **R5 — Second retarget (2026-12-05).** Upstream moved one commit in each repository while the `21a18ffb2`/`c986b166` gate ran: core `de91bf16a` (#755, offload-pool metadata in `flare inspect`, cubin deduplication, parallel scratch accounting) and recipes `6c89721e` (FlashInfer lock to `d28de1fe`, #231). The operator chose to retarget: `T3` = `de91bf16a`, `R4` = `6c89721e`, `F3` = `d28de1fe`. The stacks replay from `T2`/`R3` onto `T3`/`R4` and the gate reruns; the release stays `v0.6.2-r1`.

### Explicit rejections

- Moving to `R2`'s `5a8ceed8` for FlashInfer — rejected: `T`'s own pin is newer, and its RoCE change pairs with Helios `3222a51fc` (D4).
- A staged replay through `v0.5.1`…`v0.6.0` — rejected: there is no rename to cross, and it adds intermediate replays with no test target. `R2` on `T` is itself a pair upstream never locked (`R2` locks core `c513e46a`), so failures in that baseline are upstream's.
- Copying checks from the `v0.4.1` or `v0.5.0` move records (Kani, kernel suites, simulators, exports) — rejected: `FORK.md` names the checks.
- Squashing the stack per patch — rejected: the per-commit history is the fork's record.

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

Reviewer points recorded verbatim (condensed to one line each):
- 1. "Core replays in one hop … replay each fork directly onto its target, in parallel, until the recipes lock step." — ACCEPTED: tasks 2.1 and 2.2 run concurrently and meet at the lock — serves "Pull the latest upstream"
- 2. "Drop recipes `4fc8d402` during the replay" (upstream `gdn_recovery.py:31-37` covers it) — ACCEPTED: D8 — serves "Pull the latest upstream"
- 3. "Move Glimmer's image validation out of core and into the recipe, following MiniMax M3" — ACCEPTED: D3 — serves "Pull the latest upstream"
- 4. "The overlap list misses files where fork patches live" (`flare-cli/src/cli.rs`, `main.rs`, `release.yml`, Cargo locks, `aot.py`, `contract.py`, `helios/src/model.rs`) — ACCEPTED: proposal Blast Radius entry 15; the 44 paths of entry 5 already include them — serves "Pull the latest upstream"
- 5. "Glimmer export breaks without any replay conflict" (`muse_glimmer_nvfp4/frontend.py:28` passes `image_profile`) — ACCEPTED: D3 and task 3.1's CPU test — serves "Pull the latest upstream"
- 6. "One recipes patch has no README row" (`fe18f3dc` steering sidecar) — ACCEPTED: D8, task 5.1 — serves "Pull the latest upstream"
- 7. "The fork renamed `docs/TODO.txt` to `docs/TODO.md` … taking the fork side silently drops upstream's new entries" — ACCEPTED: D8, task 2.1 — serves "Pull the latest upstream"
- 8. "The Elephant-1 GDN buffer change overlaps upstream `0708b36c`" — ACCEPTED: D6, task 5.1 rewrites the README verdict — serves "Pull the latest upstream"
- 9. "README:87's FlashInfer pin row is stale" — ACCEPTED: task 6.1 rewrites it — serves "Pull the latest upstream"
- 10. "The FlashInfer head-ratio patch will break the image build" (`adb09a827` in `3c5c7b14`) — ACCEPTED: D6, task 3.2 decides it before the first build — serves "Pull the latest upstream"
- 11. "Proto numbering is safe, but the generator version changed" (7.36.1) — ACCEPTED: task 2.1 regenerates with the matching `protoc` — serves "Pull the latest upstream"
- 12. "Upstream reworked prefix-cache checkpoint placement, which the block-mask patch depends on" — ACCEPTED: task 2.3 reads each new checkpoint producer — serves "Pull the latest upstream"
- 13. "Expect baseline failures that are not the fork's" (recipes lock `ignition` at `c513e46a`) — ACCEPTED: the recipes baseline installs against `T` and its failures are baseline (task 4.1) — serves "Pull the latest upstream"
- 14. "The core `rr-cache` holds 17 entries from 2026-11-30" — ACCEPTED: D9, task 1.1 — serves "Pull the latest upstream"
- Performant/Correct/Efficient: fix Glimmer, choose the pin and remove the patch before the first build; take upstream's `pyproject.toml` and `uv.lock` in `28522786` and `60e8f8d7` and write one lock commit on top; `range-diff` straight after the replay — ACCEPTED: task order 3.1–3.2 before 4.1, FORK.md step 7's lock rule, task 2.3 — serves "While that is going"

## Bomb-squad findings

- Readmitted block-marked requests are refused on `T`: the fork's `continued_block_spans` extends the last span past the original prompt, and `T`'s continuation validator refuses it (`f46a99220:helios/src/model.rs:444`, readmission at `f46a99220:helios/src/server/runtime.rs:2010-2018`); the fork's test calls only `validate_prompt_data` — fixed: 2.3 — serves "Pull the latest upstream"
- Glimmer's `frontend.py:28` passes `image_profile=`, which `f46a99220:ignition/preparation/frontend.py:263` no longer takes, and both Glimmer CPU tests skip without the checkpoint (`tests/frontend/test_muse_glimmer.py:26`) — fixed: 3.1, 4.1 — serves "Pull the latest upstream"
- Elephant-1 loses its NVFP4 guard if the fork's `gated_delta.py` hunk is dropped whole as superseded (`deploy:hyperflare_recipes/components/gated_delta.py:358`; `a4f44d5e:hyperflare_recipes/components/linear.py:721`) — fixed: 2.2 — serves "Pull the latest upstream"
- The superseded head-ratio patch lives in the image recipe's shared directory, so deleting it changes how a `v0.5.0-r1` image would rebuild (`build.sh:50`) — declined: not requested; built images keep their contents, and the image recipe's own history keeps the patch for older pairs
- `R2` plus `T` is a pair upstream never locked (`a4f44d5e:uv.lock:558` names core `c513e46a`) — fixed: 4.1 (baseline failures counted as upstream's; design wording corrected) — serves "Pull the latest upstream"
- `T`'s interior-anchor budget (#660) can skip the fork's block-end checkpoint when `preserve_message_anchor` is false (`f46a99220:helios/src/scheduler/checkpoints.rs:563-564`) — fixed: 2.3 — serves "Pull the latest upstream"
- Elephant-1 and Glimmer are absent from upstream's codec-layout recipe list (`a4f44d5e:tests/recipes/test_fleet_codec_layout.py:15-29`) — fixed: 3.1 — serves "Pull the latest upstream"
- `qwen4_35b` composes `Qwen38Parameters` and so inherits the fork's `--steering-sidecar` (`a4f44d5e:hyperflare_recipes/recipes/qwen38/recipe.py:310`); a bad sidecar fails loudly — declined: not requested; carried behavior of `fe18f3dc`, recorded in its task 5.1 verdict
- `T` adds a third `apply_context_settings` call for the codec context (`f46a99220:helios/src/runtime_core/mod.rs:1043`), which the fork's four-argument form turns into a compile error — fixed: 2.1 (pass `self.device`) — serves "Pull the latest upstream"
- The FlashInfer eviction commit matches upstream #199 (`886a1a91`), and uv takes `ignition`'s FlashInfer source over the recipes fork's line (`a4f44d5e:uv.lock:403`) — fixed: 3.2 — serves "Pull the latest upstream"
- Hunted with nothing found: proto numbering, export reachability (#728), admission validation (#621), terminal-prefill rollout, `scatter_rows`, readmitted image tokens (#708), prefix keys inside spans, AsyncTransfer limits, serving-time override names, Elephant-1 GDN sizing, shared draft components.
