# rope-scaled-export Specification

## Purpose

Defines what an export prepared with rope scaling records about itself, so the rebuild record of a rope-scaled core reproduces the same context.

## Requirements

### Requirement: Rope-scaled Qwen3.8 Flash Next tables carry the attention factor
A Qwen3.8 Flash Next preparation whose checkpoint configuration declares YaRN SHALL build its rotary cos and sin tables from the installed Transformers `ROPE_INIT_FUNCTIONS["yarn"]` and multiply them once by the attention factor it returns, so the tables equal those of the Transformers rotary embedding for the same parameters; an unscaled preparation's tables SHALL be unchanged.

#### Scenario: Factor-4 tables
- **WHEN** tables are built for a configuration with `rope_type: "yarn"`, `factor: 4.0`, `original_max_position_embeddings: 262144`
- **THEN** every gathered cos and sin equals the Transformers `Qwen4ExpTextRotaryEmbedding` output for those parameters, and position 0's cos is 1.1386 to four decimal places

#### Scenario: Unscaled tables
- **WHEN** tables are built for the pinned native configuration
- **THEN** position 0's cos is exactly 1.0 in every column

#### Scenario: The factor is applied once
- **WHEN** the fork's recipes are searched for a multiplication of a target model's rotary tables by `0.1 ln(factor) + 1` outside the Transformers reference call
- **THEN** none is found

### Requirement: The plan report carries the checkpoint's rope scaling
An export whose checkpoint directory's `config.json` declares YaRN `rope_parameters` SHALL record the checkpoint's context and rope parameters in its plan report, and an export from the same directory SHALL prepare a core with the same context length. No export flag and no alias SHALL select rope scaling. An export given `--draft-model` SHALL record that a local draft folder was supplied.

#### Scenario: Config-scaled export
- **WHEN** a Qwen3.8 Flash Next checkpoint directory whose `text_config.rope_parameters` carries `rope_type: "yarn"`, `factor: 4.0` and `original_max_position_embeddings: 262144` is exported
- **THEN** the plan report records `checkpoint_context` 1048576 and the same `rope_parameters`, and the served `/v1/models` reports `max_model_len` 1048576

#### Scenario: The fork's flag and alias are gone
- **WHEN** `ignition export` is given `--rope-parameters`, or the alias `qwen3.8-flash-yarn4` or `daisyrose-27b-yarn4`
- **THEN** it fails with a usage error before any preparation starts

#### Scenario: Unscaled export is unchanged
- **WHEN** a checkpoint is exported without rope scaling
- **THEN** its plan report names no rope parameters
