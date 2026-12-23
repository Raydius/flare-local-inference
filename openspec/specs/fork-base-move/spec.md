# fork-base-move Specification

## Purpose

Defines how the core fork and the recipe fork move to a new upstream base: what is proven when work divides between the two repositories, what each fork patch must show on the new base, and what must serve before a release.

## Requirements

### Requirement: Division between the forks conserves every changed path
When a base move divides fork work between the core repository and the recipes repository, the move SHALL first replay the fork onto an upstream commit at which both repositories' trees coexist, and SHALL then prove that every path the fork changes at that commit has its content in exactly one of the two results. The core result SHALL change no path upstream extracted, and the recipes result SHALL change only extracted paths. A record SHALL map each fork commit to its core commit, its recipes commit, or the statement that it emptied.

#### Scenario: A fork-added recipe file
- **WHEN** a fork commit adds a file under a directory upstream extracted to the recipes repository
- **THEN** the file is present in the recipes result with the same content, absent from the core result, and the commit map names the recipes commit

#### Scenario: A commit touching both sides
- **WHEN** a fork commit changes a core path and an extracted path
- **THEN** the core result carries the core change, the recipes result carries the extracted change, and the map names both commits

#### Scenario: A stray file fails the proof
- **WHEN** the core result holds a file under an extracted root
- **THEN** the conservation check fails and names the path

### Requirement: Every fork patch carries a verdict on the new base
Each active patch listed in the fork's `README.md` SHALL carry one verdict on the new base: kept, adapted, or retired. A kept or adapted verdict SHALL rest on a failing probe of unpatched upstream, on a review of every upstream mechanism added in the moved range that enumerates what the patch extends, and on the patch's passing tests. A retired verdict SHALL name the upstream commit that supersedes the patch.

#### Scenario: A flag meets a new enumeration without a conflict
- **WHEN** upstream adds, inside the moved range, a record that enumerates preparation flags and a fork flag replays past it with no conflict
- **THEN** the patch's verdict is adapted, the flag is added to the record, and a test fails if a preparation flag is neither recorded nor listed as not affecting the prepared model

#### Scenario: Upstream now provides the behavior
- **WHEN** the patch's own probe passes on unpatched upstream
- **THEN** the verdict is retired and the patch notes name the upstream commit

#### Scenario: A fork flag disappears
- **WHEN** a flag present in `flare run --help` or `ignition export --help` before the move is absent after it
- **THEN** the move is incomplete unless that flag's patch carries a retired verdict

### Requirement: A served export precedes the release
A base move SHALL NOT be released until a package exported by the preparation image built from the release commits serves on the operator's GPU: a correct answer to a fixed factual prompt, a multi-turn chat, an image request when the replaced package accepted images, and a `/v1/models` capability comparison against the replaced package. A failing export or served check SHALL stop the move until its cause is found.

#### Scenario: The export serves
- **WHEN** the operator's profile is exported at its own sequence count on the new stack and the served checks pass
- **THEN** the release steps may run on those commits

#### Scenario: The package fails requests
- **WHEN** a request to the served package returns a server error
- **THEN** no tag is pushed, all other work stops, and diagnosis begins with an export from the unpatched upstream stack

### Requirement: Every fork flag and served setting stays reachable across a change in how upstream declares flags
When the moved range changes how flags or configuration reach Ignition, the move SHALL record, before the replay, every flag of `ignition export`, `ignition debug-serve`, `ignition bench` and `flare run` and every console field the served profiles use, and SHALL show after the move that each one reaches the export in the form upstream's design gives it, or that its patch carries a retired verdict. A served profile's setting that the new base rejects in its old form SHALL reach the export in its new form, and the exported core's plan report SHALL show it.

#### Scenario: A16 decode reaches the export
- **WHEN** the copy of the operator's profile, which stores `force_moe_decode_a16` true, is exported from the new image through the console
- **THEN** the export command carries `--force-moe-decode-a16`, no configuration key is rejected, and the plan report records `force_moe_decode_a16` true

#### Scenario: A recipe flag moves into the recipe
- **WHEN** `ignition export <checkpoint> --recipe qwen38 --help` runs on the new image
- **THEN** it lists `--draft-model` and `--force-moe-decode-a16`

#### Scenario: A flag nobody owns
- **WHEN** a flag of the pre-move inventory is absent from every help on the new base
- **THEN** the move is incomplete unless the flag's patch carries a retired verdict naming the upstream commit

### Requirement: An unfinished move re-freezes on the current upstream tip
When a base move has not been released and upstream has shipped past its frozen targets, the move SHALL advance each fork's already-replayed stack by exactly one rebase onto the re-fetched tip, SHALL produce every gate artifact (replay check, image, gate result, upstream rerun of its failures) from the final pair only, and SHALL NOT count a completed gate at a superseded target as evidence for the release.

#### Scenario: Upstream ships before the gate image is built
- **WHEN** `upstream/main` holds commits past the frozen targets and the gate image is not yet built
- **THEN** the operator is offered the advance; on acceptance each fork stack moves by one rebase onto the re-fetched tip with a backup tag created for the superseded tip first, and the audit and gate run only on the final pair

#### Scenario: A superseded pass may not be reused
- **WHEN** a gate already passed against a target that the advance replaced
- **THEN** the replay check, the gate and the upstream rerun of its failures run again at the new targets in an image built from the replayed final pair, and only that run is cited as the move's gate evidence

#### Scenario: Advance conflicts join the move's conflict log
- **WHEN** the single advance rebase stops on conflicts
- **THEN** every resolution is recorded in the same conflict log as the original replay's resolutions, and the step-8 range-diff triage covers them before the move is called clean

### Requirement: The replay is checked before any image is built
After each fork's replay and before a preparation image is built from it, the move SHALL run a replay check that compares the stack before the move with the stack after it. The check SHALL fail and name each finding when a function, type, module or test the fork had added no longer exists, when the replay removed an upstream line that the fork had not removed before and that no triage record accepts, when a conflict marker is present on the new tip or on any `patch/NN` branch, when a `patch/NN` branch lies outside the new stack, or when the pre-move stack is still part of the new history. In the core fork it SHALL also compile the Helios tests. Other missing fork lines SHALL be reported as one count per file. A comparison that cannot be made SHALL end differently from one that found nothing.

#### Scenario: A conflict resolution deletes fork tests
- **WHEN** a replayed file lost a test function the fork had added
- **THEN** the check fails, names the function, and no image is built

#### Scenario: A patch branch keeps conflict markers
- **WHEN** a `patch/NN` branch holds a conflict marker or is not an ancestor of the new tip
- **THEN** the check fails and names the branch, even when the new tip is clean

#### Scenario: The replay removed an upstream line on purpose
- **WHEN** a removed upstream line is recorded as accepted in the triage record
- **THEN** the check does not fail on that line

#### Scenario: The same base is given twice
- **WHEN** the old base and the new base name one commit
- **THEN** the check reports that it could not compare, and does not pass

### Requirement: The gate runs once and only its failures run on pristine upstream
The move SHALL run both forks' suites once on the replayed pair, in an image built from those commits, and SHALL then run only the tests that failed on pristine upstream at the move's targets, in the same image with the same container settings. The comparison SHALL be by test name. A failing test that passes, is skipped or does not exist on upstream SHALL block the move. A suite that ends without reporting its tests SHALL block the move. This comparison SHALL count only when the replay check passed on the same commits, because a deleted test never fails.

#### Scenario: A failure upstream shares
- **WHEN** a test fails on the replayed pair and on pristine upstream
- **THEN** it is listed as an upstream failure and does not block the move

#### Scenario: A failing test only the fork has
- **WHEN** a failing test does not exist on pristine upstream
- **THEN** it is a fork failure and blocks the move

#### Scenario: A crate does not compile
- **WHEN** a crate's test build fails, so no test name is reported
- **THEN** the gate reports a suite error and does not pass

#### Scenario: The replay check did not pass
- **WHEN** the replay check failed or was not run on the gated commits
- **THEN** the gate's result is not evidence for the move

### Requirement: The gate names what its environment lacks
Before any suite runs, the gate SHALL confirm that its container has the tools, memory locking and io_uring access the suites need, and SHALL prepare every pinned chat template with the access configured on the host. A template whose repository is gated MAY come from a public copy: the gate SHALL download it at one pinned commit, SHALL show that source, and SHALL accept it only when its SHA-256 equals the one its fixture records. When something is missing it SHALL name it and stop. A template MAY be excepted by name for one run; the tests that use it SHALL then be listed as NOT RUN and SHALL NOT be counted as passed.

#### Scenario: A gated template
- **WHEN** the configured login cannot read a template's repository and no exception names it
- **THEN** the gate names the template and stops before any suite

#### Scenario: Muse Spark's template comes from a public copy
- **WHEN** the gate prepares Muse Spark's chat template, on the replayed stack or on upstream
- **THEN** it downloads the pinned commit of the public copy, prints the repository, commit and required SHA-256, and needs no exception

#### Scenario: A template no longer matches its hash
- **WHEN** a downloaded template's SHA-256 differs from the one its fixture records
- **THEN** the gate names the template and both hashes, says that the pinned commit must be replaced when the template came from a public copy, and stops before any suite

#### Scenario: A template excepted for one run
- **WHEN** the run names that template as an exception
- **THEN** the suites run, the tests that use the template are listed as NOT RUN, and the next run without the exception stops again

#### Scenario: io_uring is refused
- **WHEN** the container refuses an io_uring call
- **THEN** the gate names io_uring and stops before any suite

### Requirement: The replayed stack replaces deploy
When a move is released, `deploy` SHALL be set to the exact commit the gate and the served checks passed on, guarded by the old commit, and the old `deploy` SHALL NOT be merged into it. The replay check SHALL pass again on the landed `deploy` before the release tag is placed on that commit. A branch cut before the move SHALL be rebased onto the new `deploy` before it lands.

#### Scenario: The old stack returns through a merge
- **WHEN** a branch cut before the move is merged with the new `deploy` and landed
- **THEN** the replay check on `deploy` fails and names the old stack

#### Scenario: Landing
- **WHEN** the operator reports that the exported cores serve
- **THEN** `deploy` moves to the gated commit in both forks, the replay check passes on it, and the tag is placed afterwards

