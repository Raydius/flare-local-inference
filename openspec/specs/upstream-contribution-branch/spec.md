# upstream-contribution-branch Specification

## Purpose

A fork patch set prepared as a pull-request branch for the upstream repository: cut on the upstream tip, carrying only the patch's own changes, validated on the branch and on the pristine base, with evidence disclosed by the artifact it came from.

## Requirements

### Requirement: The branch carries only the patch

A PR branch SHALL be cut on the recorded `upstream/main` tip and SHALL contain only the hunks of the commits that implement the patch; code, fields, aliases, tests, results, and planning records that exist only on the fork SHALL be absent, and every name the branch imports or every dataclass field it passes SHALL exist on the upstream tip.

#### Scenario: A fork-only field is dropped
- **WHEN** a recipe on the fork passes a `Recipe` field or reads a `Plan` attribute that `git grep` does not find at the upstream tip
- **THEN** the branch copy omits it and `from hyperflare_recipes.recipes import recipes; recipes()` succeeds on the branch

#### Scenario: A mixed-history file takes only the patch's hunks
- **WHEN** `git log 585159c9..deploy -- <file>` names a commit outside the patch
- **THEN** the branch takes that file's hunks from the patch's commits only

### Requirement: Commits satisfy upstream's contribution rules

Every commit on the branch SHALL carry `Signed-off-by: Ray Dollete <ray@raydollete.com>`, a personal first-person `Audit-Attestation:` trailer naming the committing agent (`<Harness> (<Specific Model>)`) before `Design-Signed-Off-By:`, and one `Design-Signed-Off-By: agent: <Harness> (<Specific Model>); design-review=<digest>; tree=<tree-digest>` trailer whose `design-review` digest is the first four hex characters of the SHA-256 of the staged upstream `docs/design-review.md` and whose `tree` digest is the first four hex characters of `git write-tree`, written only after the committing agent personally inspects the full staged diff against `docs/design-review.md` and `.agents/skills/repo-prose/SKILL.md`; a rebase onto an upstream tip whose `docs/design-review.md` differs SHALL re-review and re-attest every commit rather than only replace digests. The commit message body SHALL use ordered non-empty four-part headings (`Why:`, `What changed:`, `Claimed benefit:` / `Claimed result:` / `Claimed benefit and result:`, and `Evidence and limitations:`), and the PR description SHALL answer those same four questions in order with untested checks and limitations stated, every figure naming the base commit or package it was measured on, and no process assurances (statements that work was reviewed or is ready).

#### Scenario: Digest matches the staged document
- **WHEN** the commit is created in the branch worktree
- **THEN** `git show :docs/design-review.md` matches the `design-review=<4-hex>` digest, `git write-tree` matches the `tree=<4-hex>` digest, the `Audit-Attestation:` agent identity matches `Design-Signed-Off-By:`, and upstream's `.githooks/commit-msg` hook accepts the commit

#### Scenario: Rebase across a checklist change
- **WHEN** a PR branch is rebased onto an upstream tip whose `docs/design-review.md` digest differs from the one its trailers carry
- **THEN** every rebased commit carries freshly audited `Audit-Attestation:` and `Design-Signed-Off-By:` trailers matching the new checklist digest and staged tree OID, its message body uses the ordered four-part headings, and figures measured on the earlier base are labeled with that base

### Requirement: Validation runs on the branch and the pristine base

The patch's CPU test suites SHALL run on the branch and on a pristine checkout of the same upstream tip; the branch SHALL show no failure the base lacks, the patch's own tests SHALL be absent or failing on the base, and tests skipped on gates (environment variables, hardware, fixtures) SHALL be listed as unrun.

#### Scenario: Baseline comparison
- **WHEN** the same pytest and cargo selections run in both worktrees
- **THEN** `comm` of the sorted FAILED/ERROR ids shows nothing only on the branch

### Requirement: Evidence is disclosed by source

The PR body SHALL attribute every GPU result to the package or test run it came from (package id, image, commit) and SHALL state which checks were not run on the branch.

#### Scenario: Fork-package evidence
- **WHEN** served acceptance or retrieval numbers come from a package built from fork commits
- **THEN** the body names that package and says the rebased branch has not been exported or served

### Requirement: Hardware applicability separates observed from expected devices

A PR body that says which devices a change applies to SHALL state the condition a device must meet in terms the device reports, SHALL name each device the result was observed on with the binary and core that produced it, and SHALL list every other device as expected and not tested, each with a cited source for the property that puts it on the list; a device with no citable source SHALL be left out.

#### Scenario: One tested card and a list of expected cards
- **WHEN** a fix was loaded on an RTX 5060 Ti and is expected to matter on other cards with 32 MB of L2 cache or less
- **THEN** the body names the RTX 5060 Ti with the branch commit and the core it loaded, and lists each other card under a heading that says expected and not tested, with the source of its L2 size

#### Scenario: A card without a source
- **WHEN** no citable source gives a card's L2 cache size
- **THEN** the body does not list that card

### Requirement: A hardware test claim is about the branch's code

A PR body SHALL say a change was tested on a device only when a binary built from the PR branch's commit ran on that device, and the comparison binary SHALL be built from the branch's base commit; a result from a fork build or an earlier version of the patch SHALL be attributed to that build and SHALL NOT stand as the branch's test.

#### Scenario: Base fails, branch loads
- **WHEN** the same core is loaded on the device with a binary from the base commit and a binary from the branch commit
- **THEN** the body reports both outcomes with both commit ids and names which code path the load exercised and which paths it did not

### Requirement: A patch spanning both repositories is offered as two linked PRs

A patch whose files belong to both the runtime repository and the recipes repository SHALL be offered as one PR per repository, each cut on that repository's recorded upstream tip and holding only files that repository owns; the runtime PR SHALL be pushed first, each PR body SHALL link the other, and the recipes PR body SHALL name the runtime PR as its prerequisite. The recipes PR SHALL leave the Ignition source and the lock as upstream has them. A GPU claim in either body SHALL come from one image built from the two PR heads together, with the lock pinned to the runtime head only in a local commit that is never pushed to either PR.

#### Scenario: Runtime branch holds no recipe-owned path
- **WHEN** `git diff --name-only <core tip>..pr/muse-glimmer` is listed on the runtime branch
- **THEN** no path starts with `ignition/recipes/`, `hyperflare_recipes/`, `qualify/` or `tests/recipes/`, and upstream's `tests/preparation/test_core_boundary.py` passes on the branch

#### Scenario: Recipes branch leaves the lock alone
- **WHEN** `git diff <recipes tip>..pr/muse-glimmer-nvfp4 -- uv.lock` is run on the recipes branch
- **THEN** the diff is empty, and the `pyproject.toml` diff holds only package-data lines

#### Scenario: Evidence names both heads
- **WHEN** a PR body reports an export or a served request
- **THEN** it names the runtime head, the recipes head, the image built from them and the core id, and the other PR's body reports the same four

### Requirement: Text-graph input packing is selected by image layout alone

A runtime PR branch that adds an image profile SHALL select text-graph input packing and its tensor layouts by `ImageLayoutKind` only; a layout that no existing kind describes SHALL get a kind of its own, named for the layout and not for the model.

#### Scenario: No packing arm reads the preparation kind
- **WHEN** `grep -n "image_preparation" helios/src/frontend/images/packing.rs` is run on the runtime branch outside its test module
- **THEN** it prints nothing

### Requirement: Superseded upstream PRs are verified on main before closing

Before closing an open upstream pull request as superseded, the contributor SHALL verify that the behavior the PR implemented is present on the target repository's `main` branch, SHALL cite the landing PR, commit, or file and line range in the closing comment, and SHALL state explicitly in that comment if any test from the PR was omitted rather than landed.

#### Scenario: PR landed in another upstream commit
- **WHEN** all production and test changes from an open PR have already landed on upstream `main` via another PR
- **THEN** the closing comment names the landing PR and commit id before closing the PR

#### Scenario: Production fix landed on main without the PR's unit test
- **WHEN** upstream `main` implements an equivalent or more general production fix but does not include a unit test from the open PR
- **THEN** the closing comment cites the file and line range on `main` and explicitly notes the omitted test name

### Requirement: Upstream candidates are checked against live main and open PRs before cutting branches

Before cutting a pull-request branch for an upstream repository, the contributor SHALL check the live upstream `main` commit and open upstream pull requests for both landed equivalents and in-flight overlaps, and SHALL drop or narrow any candidate hunk whose behavior is already landed or covered by an open pull request.

#### Scenario: Overlapping open PR narrows a candidate hunk
- **WHEN** an open upstream pull request already modifies the same component file for an orthogonal concern (such as shared scratch or workspace threading)
- **THEN** the new pull-request branch omits the overlapping hunk and retains only the unaddressed defect fix

#### Scenario: Live upstream main already carries a fix
- **WHEN** the live upstream `main` tip contains a fix that local tracking refs did not yet include
- **THEN** that candidate is dropped instead of opening a duplicate pull request

