## REMOVED Requirements

### Requirement: DSpark is a selectable proposal method of the dense Qwen recipe
**Reason**: The fork is dropping all Qwen3.8-27B dense checkpoint optimizations, including DSpark drafting on `qwen38_dense`.
**Migration**: Use upstream `qwen38_dense` with its default `dflash2` proposal method (or `--no-mtp`).

### Requirement: The draft is pinned and validated
**Reason**: The pinned `RadixArk/Qwen3.8-27B-DSpark` draft loader and validator are removed with dense Qwen DSpark support.
**Migration**: None; upstream `qwen38_dense` downloads and validates its own pinned DFlash2 draft.

### Requirement: DSpark prepares at most seven draft tokens
**Reason**: DSpark-specific draft token bounds on `qwen38_dense` are removed with dense Qwen DSpark support.
**Migration**: Use upstream `qwen38_dense` DFlash2 draft token limits (up to fifteen draft tokens).

### Requirement: Draft history covers every accepted position
**Reason**: Paged DSpark draft history regions and writers on `qwen38_dense` are removed with dense Qwen DSpark support.
**Migration**: None; upstream `qwen38_dense` manages its own DFlash2 draft context rings.

### Requirement: Draft logits follow the published model
**Reason**: The `DSparkDraftModel` reference and prepared draft graphs for `qwen38_dense` are removed.
**Migration**: None; upstream `qwen38_dense` DFlash2 drafting remains available.

### Requirement: Options that do not apply to the draft are refused
**Reason**: DSpark-specific CLI option refusals on `qwen38_dense` are removed with dense Qwen DSpark support.
**Migration**: Upstream `qwen38_dense` validates flags for its supported `dflash2` method only.

### Requirement: DaisyRose is a checkpoint of the dense Qwen recipe
**Reason**: The `daisyrose-27b` alias and pinned `RadixArk/DaisyRose-27B-NVFP4` declaration are removed from `qwen38_dense`.
**Migration**: Pass a local checkpoint directory or Hugging Face repository identifier directly to upstream `qwen38_dense` if needed.

### Requirement: A dense Qwen checkpoint may extend its context by declared rope scaling
**Reason**: Config-driven YaRN scaling on `qwen38_dense` is removed as part of dropping dense-27B fork patches.
**Migration**: Serve dense Qwen checkpoints at upstream's native 262,144-token context; config-driven YaRN remains supported upstream for `qwen38` (MoE).

### Requirement: The dense Qwen recipe accepts images
**Reason**: Fork-specific dense image-input and DaisyRose/DSpark vision-cost patches are retired; upstream `qwen38_dense` already implements image input natively.
**Migration**: Use upstream `qwen38_dense` image support directly.

### Requirement: Existing cores and DFlash2 preparation are unchanged
**Reason**: Removing the fork's dense-27B patches restores `qwen38_dense` DFlash2 preparation directly to upstream `6c89721e`, leaving no fork DSpark layout to guard against.
**Migration**: Upstream `qwen38_dense` owns DFlash2 layout stability; previously exported cores remain loadable by Helios.

### Requirement: Qualification is stated from measurement
**Reason**: Dense Qwen DSpark qualification records and unrun DSpark TODO entries are retired with dense Qwen DSpark support.
**Migration**: Retired patch notes in both repositories' `README.md` preserve the historical retirement reason.
