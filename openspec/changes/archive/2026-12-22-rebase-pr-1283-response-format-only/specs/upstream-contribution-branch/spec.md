## MODIFIED Requirements

### Requirement: Commits satisfy upstream's contribution rules

Every commit on the branch SHALL carry `Signed-off-by: Ray Dollete <ray@raydollete.com>`, a personal first-person `Audit-Attestation:` trailer naming the committing agent (`<Harness> (<Specific Model>)`) before `Design-Signed-Off-By:`, and one `Design-Signed-Off-By: agent: <Harness> (<Specific Model>); design-review=<digest>; tree=<tree-digest>` trailer whose `design-review` digest is the first four hex characters of the SHA-256 of the staged upstream `docs/design-review.md` and whose `tree` digest is the first four hex characters of `git write-tree`, written only after the committing agent personally inspects the full staged diff against `docs/design-review.md` and `.agents/skills/repo-prose/SKILL.md`; a rebase onto an upstream tip whose `docs/design-review.md` differs SHALL re-review and re-attest every commit rather than only replace digests. The commit message body SHALL use ordered non-empty four-part headings (`Why:`, `What changed:`, `Claimed benefit:` / `Claimed result:` / `Claimed benefit and result:`, and `Evidence and limitations:`), and the PR description SHALL answer those same four questions in order with untested checks and limitations stated, every figure naming the base commit or package it was measured on, and no process assurances (statements that work was reviewed or is ready).

#### Scenario: Digest matches the staged document
- **WHEN** the commit is created in the branch worktree
- **THEN** `git show :docs/design-review.md` matches the `design-review=<4-hex>` digest, `git write-tree` matches the `tree=<4-hex>` digest, the `Audit-Attestation:` agent identity matches `Design-Signed-Off-By:`, and upstream's `.githooks/commit-msg` hook accepts the commit

#### Scenario: Rebase across a checklist change
- **WHEN** a PR branch is rebased onto an upstream tip whose `docs/design-review.md` digest differs from the one its trailers carry
- **THEN** every rebased commit carries freshly audited `Audit-Attestation:` and `Design-Signed-Off-By:` trailers matching the new checklist digest and staged tree OID, its message body uses the ordered four-part headings, and figures measured on the earlier base are labeled with that base
