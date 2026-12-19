# fork-base-move delta

## ADDED Requirements

### Requirement: An unfinished move re-freezes on the current upstream tip
When a base move has not been released and upstream has shipped past its frozen targets, the move SHALL advance each fork's already-replayed stack by exactly one rebase onto the re-fetched tip, SHALL build every gate artifact (image, baseline record) from the final pair only, and SHALL NOT count a completed baseline-versus-gate pass at a superseded target as evidence for the release.

#### Scenario: Upstream ships before the gate image is built
- **WHEN** `upstream/main` holds commits past the frozen targets and the gate image is not yet built
- **THEN** the operator is offered the advance; on acceptance each fork stack moves by one rebase onto the re-fetched tip with a backup tag created for the superseded tip first, and the audit and gate run only on the final pair

#### Scenario: A superseded pass may not be reused
- **WHEN** a baseline-versus-gate comparison already passed against a target that the advance replaced
- **THEN** the baseline is re-recorded at the new targets and the comparison re-runs in an image built from the replayed final pair, and only that run is cited as the move's gate evidence

#### Scenario: Advance conflicts join the move's conflict log
- **WHEN** the single advance rebase stops on conflicts
- **THEN** every resolution is recorded in the same conflict log as the original replay's resolutions, and the step-8 range-diff triage covers them before the move is called clean
