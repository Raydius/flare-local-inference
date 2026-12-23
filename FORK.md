# Fork maintenance — local Flare builds

This fork carries local changes as a **rebaseable patch stack** on top of
`NVIDIA/hyperflare-inference` (formerly `NVIDIA/flare-local-inference`), to produce local `flare` images for the vLLM console
(`~/LocalApps/vllm-env`). The doctrine is the same as `~/dev/vllm`'s
(`git -C ~/dev/vllm show patch/00-fork-tooling:FORK.md`); this file is the Flare
specifics and the live patch index.

The fork is two repositories, because upstream keeps model recipes in a repository of their own:
the **core fork** (this repository: the Rust runtime, the `flare` CLI and the `ignition`
library) and the **recipes fork** (`Raydius/hyperflare-recipes`: `hyperflare_recipes/`,
`qualify/`, the model tests and the lock that a preparation environment installs from). This
file specifies the workflow for both.

**Scope (operator decision, 2026-10-20):** useful local builds first. Upstreaming to
NVIDIA is out of scope until a patch proves worth it, so the upstream contribution gates
in `AGENTS.md` (maintainer-request scope, the `.githooks/commit-msg` design-review hook,
the Claude Opus 5.5 kernel/optimization ban) do not apply here — the operator overruled
them. The hook is nonetheless enabled in this clone (`core.hooksPath=.githooks` in
`.git/config`), so every commit needs one `Design-Signed-Off-By` acknowledgment as
`docs/design-review.md` describes. Patches that prove worth it now go upstream as PRs from
`pr/*` branches cut on `upstream/main` (#211 and #212, opened 2026-11-04/05; #211 closed
2026-11-18 as superseded by upstream, its patch retired 2026-11-19).
`AGENTS.md`'s architecture and package-compatibility rules still describe how Flare works;
break them knowingly, not by accident.

## Remotes

Core fork, clone `~/dev/flare-local-inference`:

| Remote     | URL                                                  | Role                      |
| ---------- | ---------------------------------------------------- | ------------------------- |
| `origin`   | `git@github.com:Raydius/flare-local-inference.git`   | our fork (push here)      |
| `upstream` | `https://github.com/NVIDIA/hyperflare-inference.git` | NVIDIA (fetch-only; push URL is `DISABLE`); the repository was named `flare-local-inference`, then `spark-local-inference`, and GitHub redirects both names |

Recipes fork, clone `~/dev/hyperflare-recipes`:

| Remote     | URL                                                             | Role                      |
| ---------- | --------------------------------------------------------------- | ------------------------- |
| `origin`   | `git@github.com:Raydius/hyperflare-recipes.git`                 | our fork (push here)      |
| `upstream` | `https://github.com/local-inference-lab/hyperflare-recipes.git` | upstream recipes (fetch-only; push URL is `DISABLE`) |

## Branch model

```text
base/current (tag → an upstream commit)
  └─ patch/00-fork-tooling      # this file + scripts/fork/ (never upstreamed)
       └─ patch/01-<topic>       # one logical change each
            └─ patch/NN-<topic>  # topmost patch = what you build
                 └─ deploy           # README patch notes + DFlash2 work; GitHub default branch
```

- **`deploy`** — the patch stack, the commits that keep README's patch notes current, and
  the DFlash2 work merged above them (2026-11-04; it has no `patch/NN` branches and is
  inventoried in README's Active patches). It is the GitHub default branch, so the notes show on the repo page, and
  `rebase.sh`'s default `STACK_TIP`. A new patch goes below it: `git rebase --onto patch/NN-<new>
  patch/NN-<old> deploy`, then add the README row and amend.

- **`main`** — pristine mirror of `upstream/main`; only ever fast-forwarded
  (`scripts/fork/sync.sh`, `NO_PUSH=1` to skip pushing it to `origin`).
- **`base/current`** — the upstream commit the stack sits on: `706fdae0f`, the tip of
  upstream `main` for the 2026-12-23 move (one commit after `v0.7.10`
  `463adadbd`). Each base move keeps the refs it replaced as
  `backup/pre-rebase-<date>-*` tags. README's patch tables give each patch's verdict on this
  base, and [docs/TODO.md](docs/TODO.md) lists the checks a move did not run. The recipes
  fork's `base/current` is `92d9f7f3f`.
- **Moving to a newer upstream:** follow [Moving to a newer upstream](#moving-to-a-newer-upstream).

### The recipes fork

The recipes fork has the same mirror, base tag and `deploy` branch, and no `patch/NN` branches:

```text
base/current (tag → an upstream recipes commit)
  └─ deploy      # the fork's recipe commits, then its lock on one core commit
```

- **`main`** mirrors `upstream/main` of `local-inference-lab/hyperflare-recipes` and is only
  fast-forwarded.
- **`base/current`** names the upstream recipes commit `deploy` sits on. It moves in every core
  base move, never separately and never skipped. When the owner's core target is the latest
  upstream `main`, the recipes target is the latest upstream recipes `main`. For a named core
  tag or commit, upstream recipes has no release tags, so the target is the last upstream recipes
  commit dated before it.
- **`deploy`** carries the fork's recipes and recipe changes. Its `pyproject.toml` names
  `ignition` by the core fork's URL and one exact core commit, and FlashInfer by an exact
  revision; a tracked `uv.lock` records both. Upstream floats `ignition` and FlashInfer on
  `main` and tracks no `uv.lock`.
- **Scripts.** The recipes fork has no copy of `scripts/fork/`. `sync.sh`, `rebase.sh` and
  `replay_check.sh` act on the repository of the working directory, so run core's from the recipes
  clone: `cd ~/dev/hyperflare-recipes && NO_PUSH=1 bash
  ~/dev/flare-local-inference/scripts/fork/sync.sh`, and the other two the same way. `gate.sh`
  runs once for both forks, from the core clone.
- **Pairing.** A release is one tag name, `vX.Y.Z-rN`, in both forks: `vX.Y.Z` is the newest
  upstream core release tag that is an ancestor of the stack's base commit, which may lie past
  that tag, and `N` counts fork revisions of it from 1
  ([docs/packaging-and-release.md](docs/packaging-and-release.md#release-tags)). The recipes fork's tagged commit locks
  `ignition` at the core fork's tagged commit. Change the core commit in the recipes fork's
  `pyproject.toml`, then `uv lock`; the image build below refuses a lock that names another
  core commit. The core fork's tag publishes the serving image and the release binaries; the
  recipes fork has no workflow, and its release is the tag.

## Moving to a newer upstream

A base move replays the patch stack onto a newer upstream commit. Follow every step in order. A
replay that finishes without a conflict is not evidence that the result is correct: git merges
silently into code upstream restructured, and only the checks below find it.

The target is the tag or commit the owner names, exactly. Every test, export and served check
of the move runs on that target: the gate on the replayed stack, in an image built from the
commits under test, and its failing tests on pristine upstream at the target. No test runs at an
older commit or tag, and no image built from an older commit is a test environment, including
the image that serves the operator's profile before the move. A result from an older commit or
image says nothing about the move and does not count toward any step below.

A base move always moves both forks: the core fork and the recipes fork, each onto its target,
in the same move. Every step below applies to both. A move of the core fork alone is incomplete:
no gate counts, no image is handed over and no release is tagged until both forks sit on their
targets.

The checks of a base move are the steps below and nothing else. A previous move's record is not a
checklist: a suite, model check, kernel suite or export it ran is not added to a later move
unless a step below names it.

A base move never runs the scheduling simulator's estimator catalog
(`python -m scripts.scheduling_sim.learning`, any preset): it saturates every host core for
most of an hour, and the owner has forbidden it on this host.

**Before the replay**

1. Move to the upstream tag or commit the owner names, and record the target by commit, never
   by the moving `upstream/main`. A short range conflicts less than a long one.
2. Work on a `wt/<change>` branch in its own worktree. `deploy` moves only after the gates below
   pass. Tag `deploy`, every `patch/NN` branch and `base/current` as `backup/pre-rebase-<date>-*`.
3. Note what the scripts below need, for each fork:
   - the old base and the old tip, as the `backup/pre-rebase-<date>-*` tags of step 2;
   - `protoc` on `PATH`, or `PROTOC` set to its path, for the replay check's Helios compile;
   - access from the host to the chat templates' Hugging Face repositories, for the gate. Muse
     Spark's needs no login: `gate.sh` takes it from a public copy pinned in `PUBLIC_COPIES`.
4. Read `git log --stat <base>..<target>` for commits that rename or move directories. Replay onto
   each such commit first, then onto the target. Git follows a fork edit through a rename only at
   the commit that performs it.
   - When upstream moves directories into the recipes repository, replay onto the core commit
     that renames them while both trees are still in core. That intermediate result is a replay
     step, not a test target: check it with step 8, and run no test suite on it.
   - Divide the result by path: replay the core side onto the upstream commit that deletes the
     moved trees, and the recipes side onto the recipes commit whose trees equal core's at the
     rename commit (compare `git rev-parse <commit>:<directory>` in both repositories).
   - Prove the division before going on: for every path in `git diff --name-only <rename commit>
     <replayed tip>`, `git rev-parse <replayed tip>:<path>` equals the blob in exactly one result;
     `git diff --name-only <delete commit> <core result>` names no moved path, and the recipes
     result changes only moved paths. Keep a map from each replayed commit to its core commit,
     its recipes commit, or both.

**The replay**

5. In each fork's clone, run `scripts/fork/rebase.sh <commit>` from a copy outside the worktree,
   with `STACK_TIP` set to the `wt/` branch (the recipes fork has no copy of the script; core's
   acts on the repository of the working directory): the script is part of the stack, and a shell reads a script while it runs.
   For the same reason, never edit a script that a running container or shell is executing. When
   the `wt/` branch still sits on `deploy`'s commit the script refuses the tip; run its
   `git rebase --onto <commit> base/current <tip> --update-refs` and `git tag -f base/current
   <commit>` directly, because `deploy` is meant to stay. Either way, the replay check of step 8
   follows before anything is built.
6. Set `merge.renameLimit` above the number of renames in the range and `merge.conflictStyle` to
   `diff3`, so every conflict shows the merge base. Keep `rerere` on, and first move aside the
   `.git/rr-cache` entries recorded by any move that was not verified: `rerere` replays them unseen.
7. Resolve each conflict to both sides on upstream's structure, and log one line per conflicted
   commit. Continue a conflicted commit with the commit-msg hook off, so it keeps its original
   acknowledgment.
   - Apply a fork change where upstream moved the thing it changes. Git pairs a file with the
     nearest similar file, which can be the wrong one, and leaves fork-added files at paths
     upstream renamed away.
   - Regenerate `ignition/preparation/runtime_core_pb2.py` from the merged
     `helios/proto/runtime_core.proto` with `protoc` from the protocolbuffers/protobuf release
     `v36.2` (asset `protoc-36.2-linux-x86_64.zip`, `protoc --version` reports `libprotoc 36.2`):
     that release reproduces upstream's committed gencode byte for byte (re-measured at
     `e6ec8ebc0`; the `v36.1` asset emits the older `7.36.1`-header gencode and no longer matches,
     and the preparation image's bundled `libprotoc 3.21.12` predates the version header). Pin by
     release, never by whatever generator is on hand and never by the gencode header alone — the
     header reads `Protobuf Python Version: 7.36.2`, the Python runtime's version window, matching
     the repository's pinned runtime (`protobuf>=7.36.2,<8`) through
     `ValidateProtobufRuntimeVersion`. The exact invocation runs once per commit that changes the
     proto, with the merged proto alone in `pb2-merge/src`, and its output is copied over the
     committed file:
     `protoc-36.2/bin/protoc --proto_path=pb2-merge/src --python_out=pb2-merge/out runtime_core.proto`.
     Never merge the gencode by hand, and never let rerere resolve this file — regenerate over it.
     Confirm the fork's field and enum numbers are still free in upstream's proto.
   - Drop per-commit `uv.lock` hunks through the replay and leave FlashInfer at upstream's
     `main` source. The FlashInfer pin is selected afterwards, by running the fork's FlashInfer
     cases on the FlashInfer `main` commit current at the core target, and `uv.lock` is written
     once at the top (`git add -f uv.lock`).
   - When upstream moves documentation to the recipes repository in a commit after the split,
     take upstream's text in core, count the fork lines set aside in the conflict log, and port
     them to the recipes fork's document in one commit above its replayed stack.
   - In the recipes fork's `pyproject.toml`, name `ignition` by the core fork's URL and the exact
     core commit, then `uv lock`. Until that commit is pushed, resolve it from the local clone
     with a git `url.<local clone>.insteadOf` setting for that command only, so both files keep
     the GitHub URL.
   - Drop a commit that upstream supersedes, and name the upstream commit in the log. Compare the
     two implementations file by file before dropping, and list what the fork's had that
     upstream's lacks.

**After the replay**

8. Run the replay check in both forks' clones, with core's copy of the script and the new tip
   checked out:

   ```bash
   scripts/fork/replay_check.sh <old-base> <old-tip> <new-base> <new-tip> --details <file>
   ```

   It names lost fork definitions and tests, upstream lines only the new stack removes, conflict
   markers, `patch/NN` branches outside the tip, and an old stack in the new history. In core it
   then compiles the Helios tests. Build no image until it passes. A reviewed loss goes into a file
   given with `--accept`, copied from the report. Read the lines `--details` lists, then check what
   the script does not:
   - every `ignition` and `hyperflare_recipes` import in the tree resolves to a module that exists;
   - each fork-changed file that upstream did not touch equals its pre-move content, apart from
     moved module paths;
   - `git range-diff <old base>..<old tip> <new base>..<new tip>`, for each replay that crosses
     no rename, marks with `!` only commits that the conflict log names or whose difference is
     confined to context lines;
   - for each record upstream added in the range that enumerates what a patch extends
     (preparation flags, the rebuild record, recipe registration, weight-container fields, tuning
     identities, declared costs), the patch's item is in it.
9. Set the recipes lock to the final core commit and build the preparation image from the two
   replayed commits with `build.sh <core> <recipes>` in the image recipe, which refuses a lock
   that names another core commit. From the core clone, run the gate on that image, then its
   failing tests on pristine upstream:

   ```bash
   scripts/fork/gate.sh run --image <image> --core <core> --recipes <recipes> --out <dir>
   scripts/fork/gate.sh upstream --core-base <core-base> --recipes-base <recipes-base> --out <dir>
   ```

   - The comparison is valid only after the replay check passed on the same commits, because a
     deleted test never fails.
   - `FORK FAILURE` and `SUITE ERROR` block the move; `upstream failure` does not. Fix and rerun
     until neither remains. A fix makes a new pair of commits: repeat step 8 and rebuild the image
     before the rerun counts.
   - The gate stops when a chat template cannot be fetched. `--without-template <recipe>` excepts
     it for one run; list the tests it reports as `NOT RUN` in step 12.
   - When Meta changes Muse Spark's template and upstream's fixture follows, the gate stops on the
     SHA-256. Replace the commit in `PUBLIC_COPIES` with one whose file has the fixture's hash.
10. Give every active patch in `README.md` a verdict on the new base: kept, adapted, or retired
    with the superseding upstream commit. A kept or adapted verdict needs a probe that fails on
    unpatched upstream. Run `NO_PUSH=1 scripts/fork/sync.sh` in each clone as the probe for the
    fork tooling.
11. Build the release image from the commits step 9 passed on, with
    `build.sh <core> <recipes> <version>`; it differs from step 9's image only by the version.
    Hand the image tag to the operator and stop. The operator chooses, names and runs the
    exports and served checks; the agent preparing the move never starts an export, never
    creates or edits a console profile, and never picks which profiles to export. Land the move
    only after the operator reports that the exported cores serve:
    - In both forks, push the exact gated commit with
      `git push --force-with-lease=deploy:<old tip> origin <commit>:deploy`, then move the local
      `deploy` to it.
    - Never merge the old `deploy` into the replayed stack: that brings the old stack back.
      `/rad-close` makes that merge, so do not land the move with it, and rebase any branch cut
      before the move onto the new `deploy` before closing it.
    - Run the replay check of step 8 again in both forks with `deploy` as the new tip.
    - When it passes, tag the release at that tip. Commits that record or archive the move come
      after the tag.
12. Record the move in `base/current`, the backup tags, core `README.md`'s base-metadata table
    and patch tables, and the recipes fork's `README.md` summary table and gate qualification
    paragraph, and list the checks it did not run in [docs/TODO.md](docs/TODO.md). Write no
    other record of it in this repository.

## Before writing a patch: which layer?

| Layer | Paths | What a change costs |
|---|---|---|
| Serving | `flare/` (CLI), `helios/` (Rust runtime: scheduling, caches, HTTP) | Rebuild the image; the existing 107 GB format-4 packages keep loading |
| Prepared | `ignition/` (planning, capture, core export) here and `hyperflare_recipes/` (recipes, components, kernels) in the recipes fork; package format | Re-prepare + export from the original checkpoint (PyTorch / FlashInfer env), signed with your own key → a new trust-store approval; older packages must still load |

## Build a local image

Preparation images are `local/flare-ignition:<core8>-<recipes8>`, built by the console's recipe
from one committed ref of each fork, never from a working tree:

```bash
~/LocalApps/vllm-env/build/flare-ignition/build.sh <core-ref> <recipes-ref> [<version>]
```

The script archives both refs, tags the image with the first eight hex digits of each commit, and
labels it with both commits. With a version (the release tag without its `v`, such as
`0.3.2-r2`) it also tags `local/flare-ignition:<version>` and sets the image version label. It
stops before any layer builds when the recipes ref's `uv.lock` names another core commit than the
core ref. With no arguments it builds both forks' `deploy`. The build applies the FlashInfer
patches in its directory to the installed package and fails when one no longer applies, and it
fails unless the `ignition` entry point is the recipes fork's CLI.

The operator then creates the console profiles for the image and runs the exports.

## Tests

`scripts/fork/gate.sh` runs the Python and Rust suites of both forks in a container from a
`local/flare-ignition` image built from the commits under test, and holds the container settings;
the host shell cannot lock the memory the Helios tests need and lacks their build dependencies.
`scripts/fork/replay_check.sh` comes before it in a base move
([Moving to a newer upstream](#moving-to-a-newer-upstream)).

## Patch inventory

The inventory lives in [README.md](README.md#raydius-fork-patch-notes) on `deploy`, so it shows on
the fork's GitHub page. Keep both tables current there:

- **Active patches** — add a row when a patch lands. A patch whose code is in the recipes fork
  is listed here too, marked "recipes fork"; that fork's README carries a summary table.
- **Retired patches** — when upstream absorbs a patch or makes it obsolete, delete its branch and
  move its row to that table with the retirement date and why. Never drop a row.
