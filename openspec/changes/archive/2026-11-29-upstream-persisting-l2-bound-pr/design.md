# Design — upstream-persisting-l2-bound-pr

## Approach

The fix is carried: the fork's `apply_context_limits` (`helios/src/runtime_core/mod.rs:111`) moves to a PR branch as it runs today, and this change adds only the branch, its evidence, and the PR text.

- D1 Branch: a worktree `~/dev/flare-local-inference.worktrees/pr-l2-bound` on branch `pr/persisting-l2-bound`, cut at the `upstream/main` tip fetched when the task runs, holding the cherry-picks of `0d71e8920` and `2df3a6a02` squashed into one commit.
- D2 Why one commit: the second commit rewrites the first's inline loop, so two commits would show upstream a state that never needs review.
- D3 Branch contents: `helios/src/runtime_core/mod.rs` and `docs/runtime-core-design.md` only; no fork README, TODO, recipe, or planning record.
- D4 CPU validation: the Helios suite (`--features runtime-core,server`) on the branch and on a pristine worktree of the same tip, compared by sorted failure ids; the two new tests absent on the base.
- D5 Evidence core: the operator's existing Elephant-1 core, exported on GPU 0 (RTX PRO 6000) by the fork; the 7.5 GB core `gb202-tp1-202611262358` is the candidate and task 3.1 confirms it with `flare inspect`. No export runs and GPU 0 is not used.
- D6 Evidence run: on GPU 1 (RTX 5060 Ti), the same core and flags under two binaries: `flare` built from the pristine tip is expected to stop at `cuCtxSetLimit` with `CUDA_ERROR_INVALID_VALUE`; `flare` built from the branch is expected to reach ready and answer one request.
- D7 Path disclosure: the load exercises one of the three context paths; the description names it and states the other paths as unit-tested only.
- D8 Operator gate: opening the PR waits for the operator's go because it is outward-facing.
- D14 Core origin: the description says the core comes from a recipe upstream does not have and names the recipe, because the claim under test is context configuration at load, which no recipe changes.
- D9 Card list: the description states the general condition first (a device whose reported maximum is below the recorded size), then the RTX 5060 Ti as observed, then the other cards as expected from a cited L2 size and not tested; a card with no citable L2 size is left out.
- D10 The 62.5 % ratio (maximum over total L2) is reported as measured on two cards and is the stated basis for the expected list, not a property of the driver.
- D11 PR text: drafted in `drafts/pr-body.md` inside the change in upstream's four-part order with `Discord: djRadRacer`, then read by a subagent that has neither the diff nor this conversation before it is published.
- D12 Fork records: `README.md:68` takes the PR link and the two current commit ids; `README.md:39` and `docs/TODO.md:9` are rewritten to what the D6 run observed and what stays unrun.
- D13 No kernel code is designed or changed; the branch touches context configuration in Rust only.

### Explicit Rejections

- Citing the earlier Elephant-1 load as the test — rejected because it ran the first commit only, on an older fork base, and the PR would then claim a test of code it does not carry.
- Exporting a core from an upstream recipe for D6 — rejected by the operator: "I thought I already have Elephant-1 as the test"; it would also need a GPU 0 window.
- Adding GB203 or other PCI ids to the platform table in the same PR — rejected because the request names only this change and upstream requires one outcome per PR.
- Scaling the recorded size proportionally, skipping the limit, or failing with a clearer error — rejected because the clamp is the largest value the device accepts and leaves a same-device load byte-identical.

## External Review

### Peer Review Verdict

Quorum: achieved (weight 2/2, escalated to tier 1)
Certainty: 0.925
Caller Agreement: 0.9
Arbiter: ok
Sources:
- anthropic-claude-haiku-5-5 (claude-haiku-5-5) — error (HTTP 400, PEER_API_ERROR), agreement n/a
- local-ai-qllm (qLLM) — ok, agreement n/a
- google-gemini-models-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.9
- deepseek-deepseek-flash (deepseek-flash) — ok, agreement 0.95

### Review Feedback

Consensus feedback recorded verbatim:
- "Clamping to the device maximum is optimal. Proportional scaling is arbitrary and could starve persistent allocations, skipping risks sub-optimal driver defaults, and failing with a clearer error is user-hostile when the hardware can run the model." — ACCEPTED: the carried clamp is kept; the three alternatives are recorded under Explicit Rejections.
- "No other recorded limits or device attributes are affected. Performance may differ only for kernels relying on persisting-L2 access-policy windows on cards where recorded > max." — ACCEPTED: the description states that throughput on the smaller card was not measured (task 4.1).
- "To make \"tested on the RTX 5060 Ti\" a true statement about the PR code, the author must build the exact pull request branch, run tests, and serve an upstream-compatible model core exported on the PRO 6000 and loaded on the 5060 Ti. The fork-only core with an unknown protobuf field should not be used as evidence for the PR branch." — REJECTED: the operator chose the existing Elephant-1 core as the test ("I thought I already have Elephant-1 as the test"); the branch binary still runs it (D6), the description names the core's origin (D14), and task 3.3 stops if the upstream binary rejects the core for any reason other than the L2 limit.
- "State limits transparently: only two cards' L2 maxima have been measured, and the PR branch has only unit tests until run." — ACCEPTED: D7, D9 and D10.
- "For untested cards (e.g., RTX 5060, 5050, laptops, workstation cards), avoid claiming universal compatibility; use conditional phrasing to state they are theoretically susceptible and expected to need it based on smaller L2 caches, but remain untested." — ACCEPTED: D9 and the spec delta's requirement.
