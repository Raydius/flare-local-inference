# Design — close-superseded-prs-and-rebase-622

## Approach

See `proposal.md` for motivation and blast radius. Execution proceeds in two ordered parts matching the stated requirement: first close the two superseded sibling-repo PRs on GitHub, then rebase `NVIDIA/hyperflare-inference#622` onto current `upstream/main`.

1. **Close superseded PRs first (GitHub API only, no repo edits):**
   - Close `local-inference-lab/flashinfer#67` with a comment citing landing PR `#199` (`886a1a91`, which landed all three files).
   - Close `local-inference-lab/hyperflare-recipes#119` with a comment citing `main`'s `hyperflare_recipes/components/gdn_recovery.py:31-38` (`isinstance(..., triton.runtime.JITFunction)` fallback, strictly more general than `#119`) and explicitly noting that `#119`'s 8-line unit test `test_gdn_recovery_convolved_prepare_binds_short_conv_jit_kernel` is omitted.

2. **Rebase `NVIDIA/hyperflare-inference#622` (`pr/persisting-l2-bound`) onto current `upstream/main`:**
   - Run `git fetch upstream` and record the exact `upstream/main` tip (currently `60f01cb27`). Update the existing `pr-l2-base` worktree to that pristine tip and recreate/reset `pr-l2-bound` (`pr/persisting-l2-bound`) at that tip without touching `deploy` or `wt/pr-audit-k79j2e`.
   - In `helios/src/runtime_core/mod.rs` (in `pr-l2-bound`):
     - Keep `PERSISTING_L2_CACHE_LIMIT = 6`, `MAX_PERSISTING_L2_CACHE_ATTRIBUTE = 108`, and `persisting_l2_limit(recorded, device_maximum)`.
     - Add `skip_limit: Option<usize>` to `apply_context_limits` and `apply_driver_context_limits` so `NativeResources::initialize` (`!primary_context`) calls `apply_driver_context_limits(&owner.driver, device, &core.context.limits, Some(stack_limit::STACK_LIMIT_ID))?`, preserving upstream `#849`'s deferred ELF64 stack-limit sizing with zero allocation.
     - Keep `apply_context_settings(&driver, self.device, context, &effective_context)` calling `apply_driver_context_limits(driver, device, &settings.limits, None)?` and pass `self.device` at all four call sites in `prepare_kernels_with_codec`: `self.context`, `worker_context`, `compute_context`, and `codec_context` (upstream `#723`). Leave the non-primary late `STACK_LIMIT_ID` call untouched.
     - Update the `apply_context_limits` doc comment to name all four configured contexts (created, retained primary, and worker/compute/codec green contexts) and add a fourth unit test in `persisting_l2_limit_tests` verifying `skip_limit: Some(stack_limit::STACK_LIMIT_ID)` skips stack size while still bounding persisting L2 size.
   - In `docs/runtime-core-design.md` (in `pr-l2-bound`): add the persisting L2 bound phrase to section 4's `NativeResources::load` summary (`non-stack limits (bounding the recorded persisting L2 cache size by the serving device's maximum)`) without disturbing `#849`'s ELF64 stack-sizing text.
   - Review the staged diff and commit message against upstream `main`'s `docs/design-review.md` (`f9a4`) and `.agents/skills/repo-prose/SKILL.md`; commit with `Signed-off-by: Ray Dollete <ray@raydollete.com>` and `Design-Signed-Off-By: <reviewer>; design-review=f9a4` validated by `.githooks/commit-msg`.
   - Run targeted Helios `runtime_core::` CPU tests (`cargo test --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server --lib runtime_core:: --target-dir flare-cli/target`) in both `pr-l2-base` and `pr-l2-bound`, confirming zero failures unique to the branch and that all four `persisting_l2_limit_tests` pass on the branch and are absent on the base.
   - Force-push `pr/persisting-l2-bound` to `origin`, update PR `#622`'s body (four-part order, `Discord: djRadRacer`, attributing the prior RTX 5060 Ti hardware run explicitly to `59adc480f` vs `9b20aad30` and stating that the rebased commit on `upstream/main` was not re-run on GPU), and post a short rebase comment on `#622` so `flare-autobot` clears the conflict warning.

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

Reviewer points recorded verbatim:
- 1. Verify and close the two superseded sibling PRs with explicit evidence (cite `#199` / `886a1a91` on `flashinfer#67`; cite `gdn_recovery.py:31-38` on `hyperflare-recipes#119` and note that `test_gdn_recovery_convolved_prepare_binds_short_conv_jit_kernel` is omitted rather than dropping it silently) — ACCEPTED: closing comments cite the exact landing commits/lines and explicitly note the omitted unit test on `#119` — serves "Close superseded #67 and #119 first, then rebase #622"
- 2. Fetch remote `upstream/main` (`60f01cb27`) before rebasing `#622` in a dedicated PR worktree without modifying `deploy` — ACCEPTED: `git fetch upstream` updates `pr-l2-base` and `pr-l2-bound` to the live `upstream/main` tip while leaving `deploy` untouched — serves "Close superseded #67 and #119 first, then rebase #622"
- 3. Route `NativeResources::initialize` through `apply_driver_context_limits` with `skip_limit = Some(stack_limit::STACK_LIMIT_ID)` to preserve `#849`'s deferred stack sizing without allocating a filtered `Vec`, and cover all four `apply_context_settings` call sites including `codec_context` (`#723`) with `skip_limit = None`, updating `docs/runtime-core-design.md:317-319` — ACCEPTED: `skip_limit: Option<usize>` avoids allocation and preserves `#849` while covering all four `#723` contexts — serves Root Cause
- 4. Update the `apply_context_limits` doc comment, commit message, and PR `#622` body to list `codec_context` and deferred stack sizing accurately rather than copying `9b20aad30`'s pre-`#723` wording, re-review against upstream `docs/design-review.md` (`f9a4`), validate with `.githooks/commit-msg`, and keep `Discord: djRadRacer` without process assurances — ACCEPTED: commit message, doc comment, and PR body are rewritten for the new base and re-acknowledged at `f9a4` — serves "Close superseded #67 and #119 first, then rebase #622"
- 5. Add a unit test proving `skip_limit = Some(stack_limit::STACK_LIMIT_ID)` skips `STACK_LIMIT_ID` while still clamping `PERSISTING_L2_CACHE_LIMIT` — ACCEPTED: added as the fourth test in `persisting_l2_limit_tests` — serves Root Cause
- 6. Attribute the earlier RTX 5060 Ti load explicitly to `59adc480f` vs `9b20aad30` and state that the rebased commit on `60f01cb27` was not re-tested on GPU — ACCEPTED: PR body and commit message separate the prior `59adc480f`/`9b20aad30` hardware run from the rebased CPU-verified commit — serves "Close superseded #67 and #119 first, then rebase #622"
- 7. Share `--target-dir flare-cli/target` between pristine base and rebased worktrees and run targeted `runtime_core::` tests before full validation — ACCEPTED: tasks use `--target-dir flare-cli/target` and run targeted `cargo test --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server --lib runtime_core::` across both worktrees (keeping `suite_budget: 0` compliant) — serves "Close superseded #67 and #119 first, then rebase #622"
- 8. Thread `&mut Option<i32>` across the four `apply_context_settings` calls in `prepare_kernels_with_codec` and memoize `device_maximum` inside `apply_context_limits` for duplicate limit-6 entries — REJECTED: not requested
- 9. Add a unit test for negative `device_maximum` and duplicate limit-6 entries — REJECTED: not requested
- 10. Qualify `helios/manifest.md:72-74` with the persisting L2 bound in addition to `docs/runtime-core-design.md` — REJECTED: not requested
