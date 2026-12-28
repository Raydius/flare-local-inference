## ADDED Requirements

### Requirement: The muse_glimmer recipe prepares the original-el8 QAD checkpoint
The upstream-derived `muse_glimmer` recipe SHALL prepare `original-el8/Muse-Glimmer-1.5-30B-NVFP4-MXFP8-QAD` on one GPU in both published layouts: BF16 embeddings with a BF16 output head, and NVFP4 embeddings with a per-tensor FP8 output head. It SHALL keep BF16 as the default KV cache type, and SHALL apply the checkpoint's calibrated FP8 KV scales only when an FP8 KV cache is selected. Preparation of `meta-models/Muse-Glimmer-1.5-30B-NVFP4` SHALL keep the same plan and precision.

#### Scenario: BF16 head layout is planned
- **WHEN** the operator exports a local folder holding the BF16 embedding and head layout
- **THEN** planning accepts it and the KV cache type is BF16 unless `--kv-cache-dtype fp8` is given

#### Scenario: FP8 head layout is planned
- **WHEN** the operator exports a local folder holding the NVFP4 embedding and per-tensor FP8 head layout on one GPU
- **THEN** planning accepts it and the target, the DFlash2 draft, speculative resume and prompt scoring use the checkpoint's FP8 head

#### Scenario: FP8 head on two GPUs is refused
- **WHEN** the same layout is prepared for two GPUs
- **THEN** preparation fails with an error naming the per-tensor FP8 `lm_head` and one GPU

#### Scenario: Unknown layout is refused
- **WHEN** the embeddings, the head or a projection declare a quantization outside the accepted layouts
- **THEN** the configuration is rejected before any weight is loaded, with an error naming the module

#### Scenario: Meta's checkpoint is unchanged
- **WHEN** Meta's checkpoint is planned with the same options
- **THEN** the planned weight bytes equal those of the recipe without this support, and no KV scale is read
