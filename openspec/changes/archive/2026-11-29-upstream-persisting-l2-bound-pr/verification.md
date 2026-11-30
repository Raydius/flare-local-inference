# Verification — upstream-persisting-l2-bound-pr

## Verdict: PASS

Date: 2026-11-29
Tier: 2
Basis: full
Depth: full

## Dimensions

- Implemented: met. All 11 boxes have evidence that holds. PR #622 is open at head `9b20aad30`, one commit on `59adc480f` touching only `helios/src/runtime_core/mod.rs` and `docs/runtime-core-design.md`. Its code lines are identical to the fork's `0d71e8920^..2df3a6a02` diff, so the fix is carried unchanged. Three clauses are partial, none fabricated: the body describes the test core without its id or the `elephant1` recipe name (drafts/pr-body.md:41, low in Code review); task 3.1's `notes:` line (tasks.md:49) still says the L2 size is "still to be read" although its evidence line records 25,165,824, which a read-only byte search of the core's `model.safetensors` confirmed at offset 18734; the HTTP 200, SIGTERM exit, and attribute-108 values of task 3.3 have no saved artifact (the branch log ends at `Start server`).
- Reachable: met. `flare run` reaches both configuring paths: flare-cli/src/main.rs:319 → helios/src/runtime_core/model.rs:690 `NativeResources::initialize` → mod.rs:489-491 (created context) and model.rs:813 `prepare_kernels` → mod.rs:821-822 and :836-837 (retained primary, worker and compute contexts) → mod.rs:1709 → mod.rs:142 `apply_context_limits` → mod.rs:123 `persisting_l2_limit`. The only `cuCtxSetLimit` call in helios, flare, flare-cli and heliopause is mod.rs:153 inside `apply_driver_context_limits`; no bypass site and no orphaned function.
- Tested: no covering command for any box (no box carries a `Verify:` clause); `--run-verify` ran nothing. The bound has three unit tests in mod.rs:1723 `persisting_l2_limit_tests`, which pass on the branch (drafts/evidence/cpu/helios-branch.log:106-108) and fail on removal of the bound, so they are not green-either-way tests. The other two context paths are disclosed as unit-tested only in the PR body and docs/TODO.md.
- Optimal: no admissible finding. `usize::try_from(device_maximum).unwrap_or(0)` (mod.rs:105) maps a negative maximum to 0 where nearby code returns an error (mod.rs:1415), and the module-level test block departs from mod.rs's sibling-test-file layout; both are carried fork code the change deliberately does not redesign, and neither has a reachable failure.
- Reused: met; no reuse claim exists in the diff or the artifacts. The new code calls the existing `Driver` fields `device_attribute` (helios/src/runtime_core/driver.rs:232) and `context_limit` (driver.rs:242) through `driver.check`; no constant for limit 6 or attribute 108 and no integer-attribute helper on `runtime_core::driver::Driver` existed to import (`cuda.rs:776` `is_integrated` is fixed to attribute 18 on a different driver type).
- Faithful: every Stated Requirement is covered and nothing untraced is added. "Help me create a PR" → tasks 1.1-4.3, PR #622 OPEN with head `9b20aad30`. "call out the 5060 ti that it is tested on" → drafts/pr-body.md:58. "other Blackwell cards with L2 cache 32MB or smaller, listing" → drafts/pr-body.md:60-70, each with a source. "Elephant-1 as the test" → tasks 3.1/3.3 load core `gb202-tp1-202611262358` (recipe `elephant1`); drafts/pr-body.md:41 describes it as a Qwen3.5-9B core from a recipe outside `hyperflare-recipes`, which matches the vault note (qmd #b52181). README.md and docs/TODO.md changes are record updates; the PR's code behavior traces to the bug Root Cause.
- Reviewed: no high or medium findings; 5 lows. Peer coverage: complete. Peer calls for parts 1 and 2 returned without quorum (response withheld); part 3 reached quorum.
- Environment: doctor exit 1 — omp trailer and tool-call hooks absent in 24 checkouts; uncommitted edit in the hook clone's skills/rad-verify/code-review.md; engine-stamp leg not checked offline. Peer sources anthropic-claude-haiku-5-5 and anthropic-claude-sonnet-5-5 returned HTTP 400 on every call. Untracked `.playwright-mcp/` in the repository root is not part of this change. changed_files 3; suite runs: 0 in 240 min, 0 deliberate re-runs, budget 3; verify runs: 0 ran, 0 reused, 0 covered.

## Evidence audited

- [1.1 Run `git fetch upstream`, record the `upstream/main` tip, create w] — helios/src/runtime_core/mod.rs:100 — "fn persisting_l2_limit(recorded: usize, device_maximum: i32) -> usize {" — no covering command; the fork line the branch carries, identical at line 105 of `9b20aad30`
- [1.2 Write the commit message in upstream's order (why, what changed be] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md:46 — "| `9b20aad30` (this branch) | starts the server; a Completions request for "The capital of France is" returns HTTP 200 with " Paris."; exits 0 on SIGTERM |" — no covering command; trailers read from `git log -1 --format=%B 9b20aad30`
- [1.3 Run the Helios suite (`cargo test --locked --release --manifest-pa] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/cpu/helios-branch.log:106 — "test runtime_core::persisting_l2_limit_tests::applied_limits_bound_only_the_persisting_l2_size ... ok" — no covering command
- [2.1 For each candidate (RTX 5060, RTX 5050, laptop RTX 5070, 5060 and ] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/cards.md:23 — "| GeForce RTX 5050 Laptop | GB207 | 32 MiB | https://www.notebookcheck.net/Nvidia-GeForce-RTX-5050-Laptop-Benchmarks-and-Specs.934804.0.html | expected |" — no covering command
- [3.1 Run `flare inspect` (CPU only) on `~/models/.cache/flare/packages/] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md:41 — "Its manifest records the persisting L2 cache size (limit id 6) as 25,165,824." — no covering command
- [3.2 Build two images with `build.sh`, one from the pristine tip and on] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md:45 — "| `59adc480f` (base of this branch) | stops at "Initialize GPU" with `cuCtxSetLimit failed (1, CUDA_ERROR_INVALID_VALUE)` |" — no covering command; `docker images` lists repository `local/hyperflare-upstream` with tags `59adc480f` and `l2-dd18c08f`
- [3.3 On GPU 1 (RTX 5060 Ti), read attribute 108 (`CU_DEVICE_ATTRIBUTE_M] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/gpu/run-base-gpu1.log:5 — "Error: cuCtxSetLimit failed (1, CUDA_ERROR_INVALID_VALUE): invalid argument" — no covering command
- [4.1 Write `drafts/pr-body.md` in upstream's four-part order: why (the ] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md:54 — "## Cards this applies to" — no covering command
- [4.2 Give `drafts/pr-body.md` alone to a subagent with no diff and no c] — openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md:58 — "**Tested:** GeForce RTX 5060 Ti, 16 GB (GB206, 32 MiB of L2, maximum 20,971,520)." — no covering command
- [4.3 Ask the operator for the go, then push `pr/persisting-l2-bound` to] — README.md:41 — "- **Loaded with the patch on upstream `59adc480f`, not with the fork's build.** A `flare` built from the branch of [PR #622](https://github.com/NVIDIA/hyperflare-inference/pull/622) loaded the Elephant-1 core `gb202-tp1-202611262358` on an RTX 5060 Ti and answered a request." — no covering command
- [5.1 In the fork's `README.md`, replace `9efef537` in the persisting L2] — docs/TODO.md:10 — "      records, on the two paths that apply context limits for a core declaring a persistent" — no covering command

Skipped boxes: none (11 checked boxes, under the 20-box rule).

## Findings

none

## Code review

Review standard: 6891b028be72e02fee2456beafccc94b2493dd30
Peer part: path=helios/src/runtime_core/mod.rs part=1/1 blob=11cd0dc8217c992e8ffd6d549456060284a09599 status=returned reason=call 1 of 3, PR commit 9b20aad30 on base 59adc480f
Peer part: path=docs/runtime-core-design.md part=1/1 blob=ae2c815cfb11a93b103e7080aa6ce17bed1b8633 status=returned reason=call 1 of 3, PR commit 9b20aad30 on base 59adc480f
Peer part: path=README.md part=1/1 blob=a189dac6bda7db9b58785e7ad4bd69e4316e292b status=returned reason=call 1 of 3
Peer part: path=docs/TODO.md part=1/1 blob=9c079ae7b3154222f4559a54315e41de2b25074b status=returned reason=call 1 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/specs/upstream-contribution-branch/spec.md part=1/1 blob=d37a5a3764ad06c13cbb392e178be2db3b10f952 status=returned reason=call 1 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md part=1/1 blob=2a314c2fa421aeccf696f499dec67381e8315fb1 status=returned reason=call 1 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/.openspec.yaml part=1/1 blob=3b58a6cf1e025b2f6cc1a059c84bd2bf0d298ced status=returned reason=call 2 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/proposal.md part=1/1 blob=5a85bfc5a4aa71882acee73b89466fb448350c7b status=returned reason=call 2 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/design.md part=1/1 blob=3f4601dbc2536e312d89ff066a00ccc27063e8dc status=returned reason=call 2 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/cards.md part=1/1 blob=956e8d8636cccb979e5fd381d63f20fe0c926c13 status=returned reason=call 2 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/gpu/run-base-gpu1.log part=1/1 blob=c92eee5f3c07e97302c6895e38e826c4ef55de3b status=returned reason=call 2 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/gpu/run-branch-gpu1.log part=1/1 blob=474a6744fa5c34a0052f3b61717bd4dc1074aaf7 status=returned reason=call 2 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/cpu/fail3-base.txt part=1/1 blob=862440b8ca8455bb10e9e617f7d428c1207edb10 status=returned reason=call 2 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/cpu/fail3-branch.txt part=1/1 blob=862440b8ca8455bb10e9e617f7d428c1207edb10 status=returned reason=call 2 of 3, byte-identical to fail3-base.txt
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/cpu/helios-branch.log part=1/1 blob=9a513fcc8a40f3dbd2f76bab97b62df07d7d50ea status=returned reason=call 3 of 3
Peer part: path=openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/cpu/helios-base.log part=1/1 blob=5c520ab48e41ca8b73db8bb393b7345c604782ff status=returned reason=call 3 of 3
Peer coverage: complete

Call 1 (PR commit, README.md, docs/TODO.md, spec.md, pr-body.md):
Quorum: not achieved (weight 1/3, tier 2); response withheld
Certainty: 0.33
Caller Agreement: 0
Arbiter: withheld
Sources: anthropic-claude-haiku-5-5 — error (HTTP 400); local-ai-qllm — ok, agreement 0; google-gemini-flash-lite-latest — ok, agreement 1; deepseek-flash — ok, agreement 0; anthropic-claude-sonnet-5-5 — error (HTTP 400)

Call 2 (proposal.md, design.md, cards.md, GPU logs, failure lists):
Quorum: not achieved (weight 0/3, tier 2); response withheld
Certainty: 0
Caller Agreement: 0.8
Arbiter: withheld
Sources: anthropic-claude-haiku-5-5 — error (HTTP 400); local-ai-qllm — ok, agreement 0; google-gemini-flash-lite-latest — ok, agreement 0; deepseek-flash — ok, agreement 0; anthropic-claude-sonnet-5-5 — error (HTTP 400)

Call 3 (CPU suite logs):
Quorum: achieved (weight 3/3, tier 1)
Certainty: 0.87
Caller Agreement: 0.95
Arbiter: ok — the logs agree with the PR claim (1808/10 on the branch, 1805/10 on the base, the same ten failures); the cache test's panic message is truncated in the excerpt
Sources: anthropic-claude-haiku-5-5 — error (HTTP 400); local-ai-qllm — ok, agreement 0.9; google-gemini-flash-lite-latest — ok, agreement 0.8; deepseek-flash — ok, agreement 0.9

Calls 1 and 2 withheld their consensus, so no peer finding could be located; the own review below stands, each item confirmed against the code.

Low findings:
- openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md:41 — CONFIRMED, low (documentation). The published body identifies the test core by size, rank count, exporting card and base model, but not by the core id `gb202-tp1-202611262358` or the recipe name `elephant1`, which task 4.1 and design D14 asked for. The spec's "names ... the core it loaded" is met by description. Changing it means editing the published PR, which is the operator's call.
- /home/rjdollete/dev/flare-local-inference.worktrees/pr-l2-bound/helios/src/runtime_core/mod.rs:105 — PLAUSIBLE, low (hardening). A negative attribute value becomes 0 without an error; no driver is known to return a negative maximum.
- /home/rjdollete/dev/flare-local-inference.worktrees/pr-l2-bound/helios/src/runtime_core/mod.rs:147 — CONFIRMED, low (diagnostics). The operation string is the plain "cuDeviceGetAttribute", so a failed query does not name attribute 108; host.rs:60 names its attribute.
- openspec/changes/upstream-persisting-l2-bound-pr/design.md:10 — CONFIRMED, low (documentation). D4 says "the two new tests"; the commit adds three, as task 1.3's discovery line and the PR body state.
- openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/cpu/helios-branch.log:44 — CONFIRMED, low (evidence). The excerpt carries no panic message for `failed_default_clear_keeps_the_selected_entry`; the PR body's "permission error that the root user does not get" rests on the test itself, which sets `refs` to mode 0o555 and expects removal to fail (pr-l2-bound helios/src/core/cache.rs:8834), and a root user bypasses that mode.

NOT A DEFECT (checked):
- A context-limit replay that bypasses the bound — the only `cuCtxSetLimit` call is pr-l2-bound helios/src/runtime_core/mod.rs:153, inside `apply_driver_context_limits`.
- Wrong handle passed to `cuDeviceGetAttribute` — `device` is the CUdevice from `cuDeviceGet` (mod.rs:408-409), and the same handle is stored as `self.device` for :822, :836 and :837.
- A caller of `apply_context_settings` left on the old signature — its only callers are mod.rs:822, :836 and :837, all passing `self.device`.
- A recorded limit id above the persisting L2 id — format.rs:281 rejects ids above 6.

## Advisory rules judged

- Stage decay: no — tasks.md has no follow-ups heading, no task was added after verification, and each discovery line records something found while its task ran.
- Declined discoveries: adequate — task 2.1 declines to list six RTX PRO cards with no citable L2 size, which design D9 and the spec's "a device with no citable source SHALL be left out" require.
- Split-offs: no — `openspec/changes/` holds only this change besides the archive.

Armed graph: no ownership divergence in this work tree. README.md and docs/TODO.md are owned by 5.1, drafts/cards.md by 2.1, drafts/evidence/** by 1.3 and 3.3, drafts/pr-body.md by 4.1 and 4.2. The read-only tasks 1.1, 1.2 and 4.3 delivered only to the separate `pr-l2-bound` worktree and the `origin` remote, which `owns:` does not scope.

## Live UI pass

n/a — no UI surface
