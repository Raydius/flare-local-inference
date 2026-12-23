# Handoff — restore-lost-fork-tests

Put back the fork tests a rebase cut, and move the local `patch/03` branch to its clean commit.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Stopping point

- Planning is complete; none of the 3 tasks is started. No project code has changed and nothing is compiled.
- Worktree: `/home/rjdollete/dev/flare-local-inference.worktrees/restore-lost-fork-tests-wpujv8`, branch `wt/restore-lost-fork-tests-wpujv8` at `07d9e5371`. The change folder is untracked and uncommitted.
- No decision is open. No process of this session is running.

## State not in the artifacts

- The operator approved `deploy` at `07d9e5371` on 2026-12-23. The doubled tip `8481fd51e` must stay out of this branch: `git merge-base --is-ancestor 8481fd51e HEAD` must fail, at close-out too. If `deploy` has moved, look before syncing.
- Before any edit, the current Python file passed 5 of 5 and the backup's own file passed 4 of 4 against today's code. That Rust tests will pass is expected from reading only.
- The operator is serving a model on this host.
- For the final reply: the bomb-squad's three guards for future base moves (compare all test ids, compare fork-added lines per file, treat a compiler-demanded brace as truncation) were already passed to the operator and belong to the session that owns `FORK.md`.

## Resume prompt

```text
/rad-apply restore-lost-fork-tests

Work in /home/rjdollete/dev/flare-local-inference.worktrees/restore-lost-fork-tests-wpujv8 on branch wt/restore-lost-fork-tests-wpujv8 (expected at 07d9e5371, change folder untracked). First read openspec/changes/restore-lost-fork-tests/handoff.md, then the Stated Requirements in proposal.md.

Start with task 1: restore the bad_rgb loop and test_windowed_patch_image_payload_validation from the tag backup/pre-rebase-20261223-deploy and run that one file (6 tests expected). Then task 2, the Rust tests in config.rs and packing.rs (4 cargo jobs, 12 GiB watchdog). Then task 3, local patch/03 to 67d380f69.

If a restored test fails because of runtime code, stop and report; do not fix runtime code. Start no container, image build or whole-suite run. Push no patch branch without the operator's approval. Leave scripts/fork/, FORK.md and the fork-base-move spec alone.
```
