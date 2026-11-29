## ADDED Requirements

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
