## ADDED Requirements

### Requirement: Upstream candidates are checked against live main and open PRs before cutting branches

Before cutting a pull-request branch for an upstream repository, the contributor SHALL check the live upstream `main` commit and open upstream pull requests for both landed equivalents and in-flight overlaps, and SHALL drop or narrow any candidate hunk whose behavior is already landed or covered by an open pull request.

#### Scenario: Overlapping open PR narrows a candidate hunk
- **WHEN** an open upstream pull request already modifies the same component file for an orthogonal concern (such as shared scratch or workspace threading)
- **THEN** the new pull-request branch omits the overlapping hunk and retains only the unaddressed defect fix

#### Scenario: Live upstream main already carries a fix
- **WHEN** the live upstream `main` tip contains a fix that local tracking refs did not yet include
- **THEN** that candidate is dropped instead of opening a duplicate pull request
