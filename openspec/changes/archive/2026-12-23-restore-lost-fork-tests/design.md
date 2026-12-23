# Design — restore-lost-fork-tests

## Approach

- **Source of the text:** each of the four lost blocks is copied from the tag `backup/pre-rebase-20261223-deploy` by line range, never retyped.
- **Placement:** each block goes back where it was cut, before the upstream test that now stands there. The `bad_rgb` loop goes inside its own test. Every line of the current files stays, so the diff of the three files holds insertions only.
- **Port:** the two `ImageTokenLayout` literals in `helios/src/server/config.rs` gain `video_feature_token: None`. No other type that the lost tests construct changed. `packing.rs` and the Python file need no port.
- **Fidelity check:** the restored block, minus those two lines, is compared byte for byte with the backup block.
- **Python run:** the main checkout's `.venv` interpreter with `PYTHONPATH` set to this worktree, because this worktree's `.venv` has no pytest.
- **Rust run:** `cargo test` on the host, as a debug build with `-j 4`, `PROTOC` set to the cached 36.2 binary and this worktree's own `flare-cli/target`. Only the two affected test modules run.
- **Memory:** the first build is cold. A watchdog follows the build's own PID and its children, and stops them if their resident memory passes 12 GiB.
- **`patch/03`:** `git update-ref` moves the branch and names `054faa9d2` as the expected old value, so the move fails if anything else has moved the branch. The checks that `67d380f69` is in `deploy` and that no worktree or rebase uses the branch run again just before it.
- **Stop rule:** a restored test that fails for any reason other than the port stops the change. The failure is reported with its output, and the runtime code stays as it is.

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

- "Restore each block from the backup with verbatim text. Then add exactly two lines, one `video_feature_token: None` per `config.rs` test." — ACCEPTED: matches the draft — serves "Port only what the new base requires"
- "Put the `config.rs` tests back where they were, before upstream's video test, not at the end of the module", and the same in `packing.rs` — ACCEPTED: the draft placed them at the end; Placement now names the original position — serves "keeping every upstream test and line"
- "The brief misses a fourth loss": the `bad_rgb` loop ending the MiMo test — ACCEPTED: confirmed at backup lines 117 to 130, added to the proposal and to task 1 — serves "Look for any other lost assertion, helper or import"
- "The author should confirm that change was deliberate" (`_prescan` in `ignition/cli/__init__.py`) — ACCEPTED: the archived rebase design plans that rewrite, and `--recipe` is still parsed; no edit — serves "Look for any other lost assertion, helper or import"
- "Do not paste a backup tail over the current tail" — ACCEPTED: tasks 1 and 2 require a diff with no removed lines — serves "keeping every upstream test and line"
- "A passing run is not proof of restoration" — ACCEPTED: tasks 1 and 2 require each restored test name in the output and a block comparison with the backup — serves "Restore the fork tests"
- "Move the local branch with a guarded ref update" — ACCEPTED: matches the draft — serves "Repair the LOCAL branch"
- "Do not install into" this worktree's `.venv`, and confirm that `ignition` resolves to this worktree — ACCEPTED: in task 1 — serves "Run just the restored tests"
- "Use one debug `cargo test --locked --lib` build" — ACCEPTED: the draft used release mode; a debug build avoids optimization work and proves the same assertions — serves "limit cargo's parallel jobs, and keep memory well under 14 GiB"
- "Prefer a private directory unless that one is idle" (cargo target) — ACCEPTED: matches the draft — serves "leave those alone"
- "Tell that session that comparing fork-added lines finds this loss" — REJECTED: not requested as work here; passed to the operator in the reply

## Bomb-squad findings

- The `bad_rgb` loop was lost from tests/preparation/test_frontend_spec.py:116, and copying the whole backup range to the end of the file would put it in the wrong test — fixed: task 1 — serves "Look for any other lost assertion, helper or import"
- Upstream's `--gpus` argument was cut from `ignition/cli/__init__.py` by the same replay — declined: already restored by commit `850002857`
- Fork lines missing elsewhere, upstream lines missing, weakened assertions and wrong literals: hunt completed — no further defects of this class found
- Compare collected test ids and fork-added lines after a base move, and treat a compiler-demanded brace as a sign of truncation — declined: not requested; those files belong to another session
