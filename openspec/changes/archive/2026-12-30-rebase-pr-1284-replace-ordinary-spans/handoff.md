# Handoff — rebase-pr-1284-replace-ordinary-spans

## Objective & Location

Rebase and refresh upstream pull request `NVIDIA/hyperflare-inference#1284` (`fix(helios): preserve ordinary spans across Jinja replace filter and method`) onto live `upstream/main` with unpatched baseline-relative CPU validation, a single freshly audited commit, force-push, and updated PR description.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

- Planning worktree: `/home/rjdollete/dev/flare-local-inference.worktrees/pr-1284-roof00` (`wt/pr-1284-roof00` at `ab55bb282`/`deploy`; untracked `openspec/changes/rebase-pr-1284-replace-ordinary-spans/` only).
- PR worktree: `/home/rjdollete/dev/flare-local-inference.worktrees/pr-helios-jinja-replace-ordinary-spans` (`pr/helios-jinja-replace-ordinary-spans`, clean at `bcc4a59c0` on base `651d2b764`, matching `origin`).

## Stage & Stopping Point

Planning complete (`Tier: 2`, `Type: bug`, `skip_specs: true`; `radflow-lint` clean; `openspec validate --strict` valid). All three serial tasks in `tasks.md` are open; no code or PR edits have been applied.

## Essential State & Constraints

- Rebase from `bcc4a59c0` in the PR worktree (not `deploy` at `ab55bb282`, which lacks `bcc4a59c0`'s `Cow`, `Notes::push_ordinary`, and `Peekable` streaming loop).
- Fetch `upstream/main` before rebasing: local `upstream/main` (`2626e9e6c`) lags live `NVIDIA/hyperflare-inference` `main` (`056864d7b`, carrying `#1423`, `#1531`, `#1618`, and `#1571`).
- Keep scope anchored to `bcc4a59c0` plus the one-line local `track_hints` -> `has_hints` shadowing rename in `vm.rs`; two unrequested review ideas (extra edge-case tests and new fast-path/hint-cursor rewrites) were rejected as `not requested` in `design.md`.
- Build/test environment: vendored `protoc` is at `/home/rjdollete/.cargo/registry/src/index.crates.io-1949cf8c6b5b557f/protoc-bin-vendored-linux-x86_64-3.2.0/bin/protoc`; use `CARGO_BUILD_JOBS=4` and shared temporary target dir `/tmp/pr-1284-target` to stay under the 14 GiB host session memory cap.
- Upstream commit/PR rules: keep `openspec/` absent from the PR worktree, verify `.githooks/commit-msg` is active, audit the full staged diff from scratch against `upstream/main:docs/design-review.md` and `.agents/skills/repo-prose/SKILL.md` (fresh headings and personal attestation trailers computed at commit time), preserve `Discord: djRadRacer` in the refreshed PR body, and clean up `/home/rjdollete/dev/flare-local-inference.worktrees/pr-1284-base` and `/tmp/pr-1284-*`.
- Recheck mutable git, PR, and task state before acting.

## Resume Prompt

```text
/rad-apply rebase-pr-1284-replace-ordinary-spans

Read openspec/changes/rebase-pr-1284-replace-ordinary-spans/handoff.md first (working directory: /home/rjdollete/dev/flare-local-inference.worktrees/pr-1284-roof00), then execute /rad-apply on change rebase-pr-1284-replace-ordinary-spans starting with task 1 (fetch live upstream/main and rebase PR #1284 in /home/rjdollete/dev/flare-local-inference.worktrees/pr-helios-jinja-replace-ordinary-spans).
```
