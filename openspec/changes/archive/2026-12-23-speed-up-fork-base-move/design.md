# Design — speed-up-fork-base-move

## Approach

Order of a move after this change:

```text
replay both forks --> replay_check.sh (each fork) --> image --> gate.sh run
   --> gate.sh upstream (failing names only) --> served report --> deploy moves --> replay_check.sh again --> tag
```

**Short report in `scripts/fork/fork_line_survival.py`**

- A new `--summary` mode reuses the script's git helpers. Without the flag the arguments, output and exit code stay byte-identical.
- Lost fork definitions: names after `def|fn|struct|enum|class|trait|mod` in `*.rs` and `*.py` that the fork added and the new tip has nowhere in its tree. Whole names are compared, never substrings.
- Lost upstream lines: lines removed in `new-base..new-tip` that the old stack did not already remove in `old-base..old-tip`, on the same path.
- Other missing fork lines: one count per file, on every fork-changed path. They inform and do not block.
- Files upstream deleted, `openspec/`, `*.md`, `*.txt`, `*.json`, `*.jsonl`, `uv.lock` and `*_pb2.py` are outside the line comparison; the report says so.
- `--accept FILE` holds triaged losses as `<path><TAB><line or name>`, the exact form the report prints, so a reviewed line is pasted from the report.
- `--details FILE` receives every missing line, uncut.

**`scripts/fork/replay_check.sh <old-base> <old-tip> <new-base> <new-tip> [--accept FILE] [--details FILE]`**

- It acts on the repository of the working directory, like `rebase.sh`, so core's copy serves both forks.
- It refuses to compare when a commit does not resolve, the two bases are equal, or the new base is not an ancestor of the new tip.
- It fails on: lost definitions, unaccepted lost upstream lines, `<<<<<<<`, `|||||||` or `>>>>>>>` line starts on the tip or any local `patch/*` branch, a `patch/*` branch that is not an ancestor of the tip, and an old stack still in the new history.
- Old stack test: `git merge-base <old-tip> <new-tip>` must be an ancestor of `<new-base>`. Other merge commits are counted, not refused.
- After the git checks pass, and only where `helios/Cargo.toml` exists, it runs AGENTS.md's Helios test command with `--no-run`. It needs `HEAD` at the new tip with no tracked change, and `PROTOC` or `protoc` on the path.
- All git findings print together; each names its file. Exit 0 passes, 1 reports findings, 2 means the check could not run.

**`scripts/fork/gate.sh`, two modes, one container**

- `gate.sh run --image I --core C --recipes R --out DIR [--without-template NAME]...` runs the full gate and leaves its stopped container for the second mode when a test failed.
- `gate.sh upstream --core-base B --recipes-base B2 --out DIR` starts that same container and runs only the recorded failing names on pristine upstream, then removes the container.
- `run` refuses an image whose two commit labels differ from the commits it was given. Trees enter by `git archive` through `docker cp`; `/tmp` is never bind-mounted and no checkpoint, key or token enters.
- Container settings live in the script: `--ulimit memlock=-1:-1`, `--shm-size 8g`, `--memory 14g`, no GPU, `--security-opt seccomp=<tree>/selene-manager/deploy/seccomp-io-uring.json`.
- The first step inside the container checks `zstd`, `cargo`, `uv`, `protoc`, the memlock limit and a real `io_uring_setup` call. A missing item is named and the gate stops before any suite.
- Suites are a fixed list: core pytest, recipes pytest, and the seven crate commands of AGENTS.md with their features, one after another, each with `--no-fail-fast` for cargo.
- Each suite writes its complete output and its own exit status to files in `DIR`; no pipeline sits between a test command and its status.
- Recipes resolves the locked core commit from a bare repository copied into the container, as `build.sh` does, because that commit is not pushed yet.
- Upstream trees are installed over the same environment with `uv pip install --no-deps --reinstall` (Ignition, Heliopause, recipes), so third-party versions equal the gate's.

**Names and outcomes**

- pytest: a small plugin the script writes into the container appends one `outcome<TAB>node id` line per report. Ids with spaces survive, and collection errors are included.
- cargo: for each `Running` or `Doc-tests` target, the names of the last `failures:` list before the target's final `test result:` line, keyed by crate, target and test. The list length must equal the summary's failed count.
- `SUITE ERROR`, never a list of names: a nonzero exit with no failing name, a target without a summary line, or a count mismatch. This covers compile errors and crashes.
- Upstream names that do not exist or are skipped there did not fail there, so the failure belongs to the fork.

| Result of a failing name | Verdict |
|---|---|
| Fails on pristine upstream too | upstream failure, listed, does not block |
| Passes, is skipped, or does not exist upstream | FORK FAILURE, blocks |
| Uses an excepted template | NOT RUN, listed, never counted as passed |
| Suite did not report | SUITE ERROR, blocks |

**Templates**

- The gate calls `tests/frontend/prepare_templates.py` on the host, once per recipe directory under `helios/tests/fixtures/templates/`, with `huggingface-hub==1.33.0` (the version CI installs) through `uv run`, into a fresh directory.
- It uses the login already configured on the host. The token never enters the container, a log or the output.
- It checks that every `*.patch.json` produced its file. A missing one stops the gate, naming recipe, repository and error class.
- `--without-template NAME` accepts only a recipe that has a fixture, for that run only. Nothing stores it.
- Affected tests come from the tree under test: a `#[test]` function that names the recipe as a string literal, or every test of a file that names it outside a test function.
- A pytest test is affected when it reads the template directory and its body or parameters name the recipe.
- The upstream mode prepares upstream's own fixtures the same way, with the same exceptions.
- `PUBLIC_COPIES` in `gate.sh` maps Meta's gated Muse Spark repository to `RedHatAI/Muse-Spark-Open-816B-A42B-MXFP4xFP8` at `8b3dab841c177e8a0ad5bd1a74c93b1872eff2a9`. The gate rewrites the source in its own extracted copy of the fixture and prints it.
- The mapping is not in the fixture: upstream mode reads upstream's fixture, which names the gated repository, and an edit there would be one more fork line to carry through each move.
- `prepare_templates.py` already compares the download with the fixture's `source_sha256` and the annotated result with `result_sha256`. On a mismatch the gate prints both hashes and says to replace the pinned commit.

**Identity of the Red Hat copy**

- Red Hat's commit message for `587aa0b8` says it synced the file from Meta's base model. Nobody has compared the two by reading Meta's file, which is gated.
- The fixture's `source_sha256` was taken upstream from Meta's file at `4239e4db`; Red Hat's file at `8b3dab84` has that SHA-256, and Hugging Face lists the same git object, `2500a42b`, for both.
- Meta's present file and Red Hat's `587aa0b8` share the listed object `bf411bea` (17,159 bytes, SHA-256 `d1af9660…`). It adds a `response_format` block, so the recipe's patch refuses it.
- When upstream's fixture and the recipes fork's patch move to that version, `587aa0b8` becomes the pin.

**Documents**

- `FORK.md` keeps its step numbers, because the spec and lessons cite step 8. Step 3 no longer records a full
  baseline; it names the old base, old tip and `PROTOC` the scripts need. Step 8 opens with the replay check.
- Step 9 builds the image, runs the gate, then reruns its failures on upstream. Step 11 gains the landing rule.
  The container settings leave the text, and the Tests section points at `gate.sh`.
- `docs/TODO.md` gains one entry: the first complete gate run and Helios compile through the new scripts.
- `scripts/fork/rebase.sh` names the replay check as the next step in its success message.
- `README.md`'s fork tooling row names the new scripts.

**Landing rule in `FORK.md`**

1. After the served report, push the exact gated commit to `deploy` with `--force-with-lease=deploy:<old tip>`, in both forks, then move the local branch to it.
2. Never merge the old `deploy` into the replayed stack. `/rad-close` does that merge for a branch cut before the move, so rebase such a branch onto the new `deploy` first, and do not use it to land a base move.
3. Run the replay check again with `deploy` as the new tip.
4. Tag the release at that tip. `container.yml` and `release.yml` refuse a tag whose commit is not in `deploy`. Record and archive commits come after the tag.

## Proof without an image build or a gate run

- `replay_check.sh` runs on this move's real commits: it must fail at `997d3d777` and name the five lost definitions, fail at `8481fd51e` on the old stack, and find `patch/03` markers.
- Both scripts are tested on throwaway repositories with stand-in `cargo`, `docker` and `uv` commands.
- The result reader is tested on short excerpts of `gate2-helios.log` and `gate-core-helios.log`, stored in the test file.
- The container preflight runs once, for seconds, in the existing `local/flare-ignition:0.7.10-r1`, which must stop on the missing `zstd` and accept `io_uring`.
- The first complete gate and the real Helios compile happen in the next base move; `docs/TODO.md` is told so.

## Rejected alternatives

- Two full suite runs, as today — 34 minutes of upstream baseline for the few names that fail.
- Counting definitions instead of comparing names — three false names on this move.
- Refusing every merge commit — an ordinary `/rad-close` merge does not bring the old stack back.
- `seccomp=unconfined` — wider than the three io_uring calls the tests need.

## Risks

- A test the fork deleted on purpose is reported as lost → one accept line, copied from the report.
- A lost definition that shares its name with a surviving one is missed → the per-file count and the compile remain.
- A test that fails only beside other tests may pass alone upstream → it is reported as a fork failure, which errs toward blocking.
- The flare-cli failure likely caused by running as root stays an upstream failure on both sides.

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

Reviewer points recorded in summary, in the reviewer's numbering:
- 1, 5, 6, 7, 9: order, MODIFIED spec requirement, FORK.md steps 2 and 5, `rebase.sh` message, README row — ACCEPTED: in the Approach — serves "FORK.md order"
- 2: refuse an empty or impossible comparison — ACCEPTED: exit 2 cases — serves "It finds lost fork code"
- 3, 13: blocking findings apart from candidates, full list to a file — ACCEPTED: `--summary`, `--accept`, `--details` — serves "Its report must be short"
- 4: lost tests by exact name on all paths — ACCEPTED in part: exact names over the whole tree; not keyed by path, because upstream moves files — serves "It finds lost fork code"
- 8: tests beside `tests/test_fork_sync.py`, parser on saved excerpts — ACCEPTED — serves "Implementation must stay light"
- 10, 11: every patch branch, and upstream's lines — ACCEPTED: already in the draft — serves "It finds lost fork code"
- 12: fork-only paths — ACCEPTED: the summary covers every fork-changed path — serves "It finds lost fork code"
- 14: compare occurrence counts of fork lines — REJECTED: those lines only inform; the blocking upstream direction reads the diff itself
- 15: a name absent upstream — ACCEPTED: counts as a fork failure — serves "then rerun only the gate's failures"
- 16, 17, 18: final `failures:` list checked against the count, compile failure as its own outcome, own exit status — ACCEPTED — serves "One gate script"
- 19: environment checks before any suite — ACCEPTED: container preflight — serves "Container permission for io_uring"
- 20: run the suites as the host user — REJECTED: not requested
- 21: templates per recipe, checked per file — ACCEPTED — serves "Chat templates prepared before the gate"
- 22: fixed recipe-to-test table — REJECTED: a hand-kept table goes stale at every upstream move; the names are read from the tree under test, and a test asserts that every template use resolves to a test
- 23: fixed suite list asserted against AGENTS.md — ACCEPTED — serves "One gate script"
- 24: landing by force-with-lease, no `/rad-close` merge, old stack refused — ACCEPTED; an empty merge list — REJECTED: an ordinary merge is harmless — serves "A FORK.md landing rule"
- 25: skip crates with no failure upstream — ACCEPTED: only recorded names run — serves "then rerun only the gate's failures"
- 26: one image and settings, structured pytest results, rebuilt Heliopause — ACCEPTED: same container, plugin output, `--reinstall` — serves "Gate script"
- 26: rerun an upstream pass alone on the replay — REJECTED: not requested
- 27: two additions, settings kept in the script, profile by path — ACCEPTED — serves "One gate script"
