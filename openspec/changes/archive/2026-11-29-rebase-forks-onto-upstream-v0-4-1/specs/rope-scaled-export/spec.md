## MODIFIED Requirements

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
- **THEN** none is found; a draft model whose own configuration declares YaRN, such as the DSpark draft (factor 32 over 8,192 positions), keeps its configured attention gain

## ADDED Requirements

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


### Requirement: The dense Qwen3.8 recipe takes rope scaling from the checkpoint configuration
The `qwen38_dense` recipe SHALL select YaRN scaling only from the checkpoint directory's `text_config.rope_parameters`, validate it with the same rules the `qwen38` recipe applies, and build its target rotary tables from the Transformers reference including the attention factor; the DSpark draft's rotary SHALL follow the draft's own configuration and take none of the target's scaling.

#### Scenario: A DaisyRose YaRN directory
- **WHEN** a `RadixArk/DaisyRose-27B-NVFP4` checkpoint directory whose `config.json` carries the factor-4 YaRN block is resolved by the `qwen38_dense` recipe
- **THEN** the resolved checkpoint's context is 1,048,576 and the target tables equal the Transformers reference at sampled positions through 1,048,575

#### Scenario: An unimplemented rope type
- **WHEN** the configuration declares `rope_type: "longrope"`
- **THEN** resolution fails with a usage error naming `rope_type`

## REMOVED Requirements

### Requirement: The rebuild record carries rope scaling
**Reason**: `--rope-parameters` and the `qwen3.8-flash-yarn4` and `daisyrose-27b-yarn4` aliases leave the fork; upstream `d3d0e783` and recipes `8ba8b287` select rope scaling from the checkpoint configuration.
**Migration**: export a checkpoint directory whose `config.json` carries the YaRN `rope_parameters` block; see "The plan report carries the checkpoint's rope scaling".
