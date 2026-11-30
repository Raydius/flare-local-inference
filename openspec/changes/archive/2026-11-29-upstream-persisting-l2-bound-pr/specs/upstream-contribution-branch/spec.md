## ADDED Requirements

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
