## ADDED Requirements

### Requirement: YaRN-scaled Qwen3.8 contexts pair with DFlash2 up to 1,048,576 tokens
The `qwen38` recipe SHALL allow YaRN-scaled checkpoints declaring a serving context above 262,144 up to 1,048,576 tokens to plan and prepare with `--speculative-method dflash2` on SM120/SM121 GPUs, while preserving `DFlash2Config.validate_context` for direct callers and other recipes, continuing to reject contexts above 1,048,576, continuing to reject native checkpoints above 262,144, and continuing to reject scaled contexts on SM103.

#### Scenario: 2x and 4x YaRN checkpoints plan and prepare with DFlash2
- **WHEN** a `qwen38` checkpoint declaring YaRN `factor: 2.0` (524,288 tokens) or `factor: 4.0` (1,048,576 tokens) is planned or configured with `--speculative-method dflash2` on an SM120 GPU
- **THEN** planning and `PreparationConfig` succeed with the declared context, while a context above 1,048,576 or an SM103 GPU is rejected

#### Scenario: Shared draft context validator remains intact
- **WHEN** `DFlash2Config.validate_context(524288)` is called directly on a draft config declaring `max_position_embeddings: 262144`
- **THEN** it raises `ValueError` naming `max_position_embeddings 262,144`

#### Scenario: Draft rotary execution replays past 262,144 under CUDA graphs
- **WHEN** `PreparedContext` and `DraftAttention` execute under compiled CUDA-graph replay at positions `524,280..524,299` and `1,048,556..1,048,575` with negative M-RoPE offset `-182`
- **THEN** replay allocates zero bytes, produces finite outputs, writes wrapped FP8 ring slots accurately, and matches eager sliding-window attention parity
