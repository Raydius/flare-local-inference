## MODIFIED Requirements

### Requirement: Accepted release tag forms
A tag push SHALL publish a release only when the tag is `vMAJOR.MINOR.PATCH` or `vMAJOR.MINOR.PATCH-rN`, where each number is a decimal integer without leading zeros. `vMAJOR.MINOR.PATCH` SHALL equal the newest upstream release tag that is an ancestor of the upstream commit the fork is based on, and `N` counts fork revisions under that tag from 1. When the base is past that tag, `FORK.md` SHALL record the base commit of each fork beside the release name. The release and container workflows SHALL refuse any other tag name before resolving a version.

#### Scenario: Revision tag publishes
- **WHEN** tag `v0.3.2-r2` is pushed on a commit of the default branch
- **THEN** the container workflow and the release workflow run for that commit

#### Scenario: The base is past the newest upstream tag
- **WHEN** the forks sit on an upstream commit 27 commits past `v0.3.2` and upstream has published no newer tag
- **THEN** the release is named `v0.3.2-r2` and `FORK.md` names the core and recipes base commits

#### Scenario: A new upstream tag restarts the revision count
- **WHEN** the forks move to upstream `9375d679`, 12 commits past `v0.4.1`, the newest upstream tag that is its ancestor
- **THEN** the release is named `v0.4.1-r1` and `FORK.md` names `9375d679` and recipes `72498d4a`

#### Scenario: Malformed tag is refused
- **WHEN** a tag named `v0.3.2-r02`, `v0.3.2-rc1` or `v0.3.2-r` is pushed
- **THEN** no version-tagged image and no release is published
