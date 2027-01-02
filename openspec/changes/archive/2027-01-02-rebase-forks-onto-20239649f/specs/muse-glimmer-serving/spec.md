## REMOVED Requirements

### Requirement: Images follow the Glimmer image profile
**Reason**: Upstream `#1648` (`3640c2afa`, `SlicedCanvas`) claimed wire numbers `ImagePreparationKind = 13`, `ImageLayoutKind = 12`, and `ImageSettings` field `13` previously occupied by the fork's `WindowedPatch` profile (`770757608`), while the fork's `muse_glimmer_1_5_nvfp4` recipe was retired on 2026-12-21 in favor of upstream `muse_glimmer` (`PATCH_MERGE_IMAGE_PREPARATION` and `BRACKETED_IMAGE_LAYOUT`).
**Migration**: Export Muse Glimmer 1.5 cores through upstream `muse_glimmer`; legacy `v0.7.6-r1`–`v0.7.7-r2` `WindowedPatch` cores fail closed at Protobuf decode and are replaced by `v0.8.0-r1`+ `muse_glimmer` exports.

### Requirement: The muse_glimmer recipe prepares the original-el8 QAD checkpoint
**Reason**: Upstream recipes `#785` (`4b70b86e0`) and `#804` (`686228aa0`/`888d5eebe`) superseded the fork's QAD backport and TP=1-only FP8-head restriction, supporting both TP=1 and TP=2 for the NVFP4-embedding / per-tensor FP8 `lm_head` layout.
**Migration**: Replaced by the updated `muse_glimmer` QAD requirement below preserving the fork's BF16 KV default, `--draft-model`, `--online-mxfp8` rebuild compatibility, and `--reuse-weights` manifest invariance on top of upstream `#785` and `#804`.

## ADDED Requirements

### Requirement: Retired WindowedPatch wire payloads are refused while SlicedCanvas loads intact
Muse Glimmer 1.5 image preparation SHALL use upstream `muse_glimmer`'s stock `PATCH_MERGE_IMAGE_PREPARATION` and `BRACKETED_IMAGE_LAYOUT` wire contracts. The retired `WindowedPatch` image profile (`WINDOWED_PATCH_IMAGE_PREPARATION = 13`, `WINDOWED_IMAGE_LAYOUT = 12`, `ImageSettings.windowed_patch = 13`) SHALL be removed from Helios and Ignition so upstream `#1648` (`SlicedCanvas`) retains wire numbers `13`/`12`/`13` unmodified. Legacy `v0.7.6-r1`–`v0.7.7-r2` cores serializing `WindowedPatchImageSettings` on `ImageSettings` field `13` SHALL fail closed at Protobuf decode and SHALL never be misread as `SlicedCanvasImageSettings`.

#### Scenario: Legacy WindowedPatch payload is refused at load
- **WHEN** `helios/src/runtime_core/protobuf.rs` decodes a legacy `WindowedPatchImageSettings` payload serialized under `ImageSettings` field `13` (`WINDOWED_PATCH_IMAGE_PREPARATION = 13`, `WINDOWED_IMAGE_LAYOUT = 12`, `image_mean` / `image_std` float fields on tag 2/3)
- **THEN** Protobuf decode fails closed on the wire-type mismatch against `SlicedCanvasImageSettings.spatial_merge_size` (varint tag 2) and never constructs a `SlicedCanvas` processor

#### Scenario: SlicedCanvas image profile loads intact
- **WHEN** Helios validates and loads a core declaring `SLICED_CANVAS_IMAGE_PREPARATION = 13`, `SLICED_CANVAS_IMAGE_LAYOUT = 12`, and `ImageSettings.sliced_canvas = 13`
- **THEN** `validate_loaded_image_processor` accepts the `SlicedCanvas` layout through an exhaustive `ImageLayoutKind` match and preserves upstream `#1648` behavior

### Requirement: The muse_glimmer recipe prepares the original-el8 QAD checkpoint on upstream #785 and #804
The upstream-derived `muse_glimmer` recipe SHALL prepare `original-el8/Muse-Glimmer-1.5-30B-NVFP4-MXFP8-QAD` in both published layouts through upstream `#785` and `#804`: BF16 embeddings with a BF16 output head, and NVFP4 embeddings with a per-tensor FP8 output head across upstream's supported tensor-parallel sizes (TP=1 and TP=2). The fork SHALL keep BF16 as the default KV cache type (`--kv-cache-dtype fp8` selectable), SHALL retain `DraftModelParameters` (`--draft-model`), SHALL accept `--online-mxfp8` during `ignition rebuild` when the rebuild checkpoint descriptor omits `bf16_lm_head`, and SHALL omit disabled `online_mxfp8*` keys from `manifest_parameters()` so `--reuse-weights` stays invariant for exports without `--online-mxfp8`. Preparation of `meta-models/Muse-Glimmer-1.5-30B-NVFP4` SHALL keep its plan and precision.

#### Scenario: BF16 head layout is planned with BF16 KV default
- **WHEN** the operator exports a local folder holding the BF16 embedding and head layout
- **THEN** planning accepts it and the KV cache type defaults to BF16 unless `--kv-cache-dtype fp8` is given

#### Scenario: FP8 head layout is planned on TP=1 and TP=2
- **WHEN** the operator prepares a local folder holding the NVFP4 embedding and per-tensor FP8 head layout on one or two GPUs
- **THEN** upstream `#804`'s planning and row-padded per-tensor FP8 `lm_head` path accepts the configuration with BF16 KV default and `--draft-model` support

#### Scenario: Rebuild with --online-mxfp8 succeeds without bf16_lm_head
- **WHEN** `ignition rebuild` validates a core exported with `--online-mxfp8` whose rebuild checkpoint descriptor does not define `bf16_lm_head`
- **THEN** `MuseGlimmerParameters.validate()` accepts the rebuild descriptor instead of rejecting it

#### Scenario: Reuse-weights manifest stays invariant when --online-mxfp8 is disabled
- **WHEN** `MuseGlimmerParameters.manifest_parameters()` runs with `online_mxfp8=False`
- **THEN** disabled `online_mxfp8*` keys are omitted from the manifest parameter dict so `--reuse-weights` matches cores exported without `--online-mxfp8`

#### Scenario: Meta's checkpoint is unchanged
- **WHEN** Meta's checkpoint is planned with the same options
- **THEN** the planned weight bytes equal those of the recipe without QAD support, and no KV scale is read
