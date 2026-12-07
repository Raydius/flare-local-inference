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
- **THEN** none is found

## REMOVED Requirements

### Requirement: The dense Qwen3.8 recipe takes rope scaling from the checkpoint configuration
**Reason**: The fork is dropping all Qwen3.8-27B dense checkpoint optimizations, including config-driven YaRN scaling on `qwen38_dense`.
**Migration**: Serve dense Qwen checkpoints at upstream's native 262,144-token context; config-driven YaRN remains available upstream on `qwen38` (MoE).
