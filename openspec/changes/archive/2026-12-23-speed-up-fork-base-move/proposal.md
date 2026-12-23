# Check a base move's replay before the image build and gate it once

Tier: 2
Type: feature

## Stated Requirements

- "Make the next fork rebase faster and safer, using the findings of your own rebase speed audit."
- "Replay check (scripts/fork/replay_check.sh, extending fork_line_survival.py), with a Helios test compile, as you designed it."
- "It finds lost fork code and tests, lost upstream lines, and leftover conflict markers, including on the patch/NN branches, and then compiles the Helios tests. Its report must be short enough to act on."
- "FORK.md order: replay, replay check, image, gate, then rerun only the gate's failures on pristine upstream, valid only after the replay check passes."
- "Gate script (scripts/fork/gate.sh), as you designed it."
- "One gate script in scripts/fork/ that keeps full logs, uses cargo --no-fail-fast, reports real exit codes, and compares failures by test name."
- "Container permission for io_uring, using the existing selene-manager/deploy/seccomp-io-uring.json."
- "Chat templates prepared before the gate. Where a gated Hugging Face source needs a login, use access already configured on the machine; if there is none, the gate must name what is missing and stop, never skip silently."
- "The gate stops and names any template it cannot prepare. It continues only when that template is named as an exception for that one run, and then lists the affected tests as NOT RUN in its result. It must never count them as passed."
- "A FORK.md landing rule: how `deploy` moves, no merging of the old `deploy` back in, and the replay check run again after landing."
- "The fork-base-move spec update for the new baseline rule."
- "Reuse what scripts/fork/ already has, including fork_line_survival.py, rather than writing a second version of it."
- "Implementation must stay light on this host: the operator is serving a model here, so start no image build and no full gate run; prove the scripts with targeted tests and this rebase's recorded data."
- "Yes use it" — about the Red Hat copy of the Muse Spark chat template, added after the first archive: "The gate prepares Muse Spark's chat template from an ungated redistribution instead of the gated meta-models repository".
- "download the pinned commit, never a moving branch; check the sha256 and stop with a clear message on a mismatch; show where the template came from; note that the pin has to be updated when Meta changes its template."
- "Do not make the gate depend on the path under ~/models, because it exists only on this host. The named per-run exception stays for any other template that cannot be prepared."

Decided by the operator: the pin is Red Hat's commit `8b3dab84` (SHA-256 `2341a2d3…`), not `587aa0b8` (`d1af9660…`) as first named, because the earlier commit holds the template version the fixture and the recipe pin.

Not included: restoring the lost tests and repairing patch/03 — "a separate session, "Restore lost fork tests", is doing that now, so do not touch those files"
Not included: parallel tests, build caching, moving TODO entries, squashing — "NOT IN SCOPE: [...] parallel tests, build caching, moving TODO entries, squashing."
Not included: the missing workflow runs and release.yml rejecting -rN tags — "stay out of scope; they have been noted for the operator"
Not included: zstd in the preparation image — "zstd is being handled separately in vllm-env"

## What Changes

- A new `scripts/fork/replay_check.sh` stops a base move before the image build when the replay lost work.
- `scripts/fork/fork_line_survival.py` gains an optional short report; its present output stays the default.
- A new `scripts/fork/gate.sh` runs both forks' suites once, then reruns only the failing tests on pristine upstream.
- The gate takes Muse Spark's chat template from Red Hat's public copy at a pinned commit, because Meta's repository is gated.
- `FORK.md` puts the replay check first, replaces the full upstream baseline, and states how `deploy` lands.
- The `fork-base-move` spec requires the replay check and the failures-only comparison.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `fork-base-move`: the replay check, the failures-only comparison and the landing rule are added; the re-freeze requirement no longer names a recorded baseline.

## Impact

- Fork maintenance tooling and its documentation only. No runtime, kernel, core format, or workflow changes.
- The gate needs an image that contains `zstd`; `local/flare-ignition:0.7.10-r1` and older do not.

## Blast Radius

1. scripts/fork/fork_line_survival.py:63 — the argument parser and `main` that gain the short report
2. scripts/fork/rebase.sh:80 — prints the next step after a replay; it names "build + verify" and must name the replay check first
3. FORK.md:134 — step 3 records a full upstream baseline before the gate
4. FORK.md:214 — step 8 lists the silent-merge checks the replay check now performs
5. FORK.md:224 — step 9 builds the image and compares with the baseline
6. FORK.md:233 — step 11 moves `deploy` without saying how
7. FORK.md:109 — the introduction says tests run on upstream at the target "for the baseline"
8. FORK.md:270 — the Tests section points at "the container settings of step 3"
9. README.md:47 — the fork tooling row names only `sync.sh` and `rebase.sh`
10. openspec/specs/fork-base-move/spec.md:74 — the re-freeze requirement names a "baseline record"
11. selene-manager/deploy/seccomp-io-uring.json:1 — read by the gate, not edited
12. tests/frontend/prepare_templates.py:37 — called by the gate once per recipe, not edited
13. docs/TODO.md:45 — the list of checks not run gains one entry for the scripts' first complete run
14. grepped 'fork_line_survival|scripts/fork' across README.md FORK.md docs tests openspec/lessons.md — found only the sites above and `tests/test_fork_sync.py`, which covers `sync.sh`

Lessons consulted: openspec/lessons.md#clean-merge-silently-drops-fork-edits, openspec/lessons.md#a-rebase-tests-only-the-target-the-owner-named, openspec/lessons.md#upstream-moves-mid-replay-refreeze.
