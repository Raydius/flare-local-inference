## ADDED Requirements

### Requirement: Superseded upstream PRs are verified on main before closing

Before closing an open upstream pull request as superseded, the contributor SHALL verify that the behavior the PR implemented is present on the target repository's `main` branch, SHALL cite the landing PR, commit, or file and line range in the closing comment, and SHALL state explicitly in that comment if any test from the PR was omitted rather than landed.

#### Scenario: PR landed in another upstream commit
- **WHEN** all production and test changes from an open PR have already landed on upstream `main` via another PR
- **THEN** the closing comment names the landing PR and commit id before closing the PR

#### Scenario: Production fix landed on main without the PR's unit test
- **WHEN** upstream `main` implements an equivalent or more general production fix but does not include a unit test from the open PR
- **THEN** the closing comment cites the file and line range on `main` and explicitly notes the omitted test name
