helios, ignition: add Muse Glimmer image profile and Windowed image layout

Multimodal checkpoints whose vision encoder runs windowed self-attention over
32x32 patch cells before merging 2x2 blocks into bracketed image tokens need
native Helios image preprocessing and model-neutral window-layout staging.
Selecting text-graph input packing from `ImagePreparationKind` would couple
graph-input layout staging to an image-preprocessing identifier, which Helios's
contract boundary prohibits. Declaring an independent `WINDOWED_IMAGE_LAYOUT`
(`ImageLayoutKind::Windowed`) keeps preprocessing and graph-input packing
orthogonal so any windowed vision encoder can stage window segment lengths and
raster-to-packed reverse indices without referencing a model profile.

Before this change, `helios/proto/runtime_core.proto` and `helios/src/model/contract.rs`
ended at `PADDED_GRID_IMAGE_PREPARATION = 10` and `CLASS_TOKEN_IMAGE_LAYOUT = 10`,
`helios/src/frontend/images/resize.rs` parameterized resampling with boolean flags
without Lanczos support, and `helios/src/frontend/images/record.rs` encoded only
single-format prepared-image records without window vectors. This commit adds
`MUSE_GLIMMER_IMAGE_PREPARATION = 11`, `MuseGlimmerImageSettings` (`ImageSettings`
member 11), and `WINDOWED_IMAGE_LAYOUT = 11` across `helios/proto/runtime_core.proto`,
regenerated `ignition/preparation/runtime_core_pb2.py`, `ignition/preparation/frontend.py`,
`helios/src/model/contract.rs`, and `helios/src/runtime_core/{describe,protobuf}.rs`.

In `helios/src/frontend/images/resize.rs`, boolean filter arguments are replaced
across callers in the shared resampler module by a `Filter` enum adding
`resize::lanczos` antialiased Lanczos-3 resampling alongside Bilinear and Bicubic.
`helios/src/frontend/images/patch_merge.rs` extracts `bracketed_prompt`, and
`helios/src/frontend/images/muse_glimmer.rs` adds `muse_glimmer::Processor` and
`muse_glimmer::window_plan` producing 32x32 window-ordered `(temporal, channel, y, x)`
patches, four-tap bilinear position interpolation, cumulative window segment
lengths, and raster-to-packed reverse indices. `helios/src/model/prompt.rs` routes
`ImageLayoutKind::Windowed` to bracketed prompt expansion, and
`helios/src/frontend/images/packing.rs` stages `vision_pixel_values`, interpolation
tensors, `vision_positions`, `vision_cu_seqlens`, `vision_cu_window_seqlens`, and
`vision_reverse_index` from `ImageLayoutKind::Windowed` alone while leaving
`ImageLayoutKind::Bracketed` unchanged.

In `helios/src/frontend/images/record.rs`, `ProcessedImages::encode` writes
`FLAREIMG\x02` with trailing window vectors while `ProcessedImages::decode`
branches on the version byte so `FLAREIMG\x01` records written by earlier builds
still decode with empty window vectors and trailing-byte validation intact.
`helios/src/frontend/images/conditioned.rs` removes wildcard arms in `valid_processed`
and compares cached `cu_window_seqlens` and `reverse_index` by value against
`muse_glimmer::window_plan`.

Expected effect: existing runtime cores and `FLAREIMG\x01` prepared-image cache
records continue to load and decode without re-export or cache invalidation, while
older engines reject cores declaring profile 11 or layout 11 with an explicit
unsupported-enum error. Measured result on core `gb202-tp1-202611300932` (exported
on an NVIDIA RTX PRO 6000 Blackwell Workstation Edition SM120 96 GB GPU from
container image `local/flare-ignition:08b3134a-e758d766`, digest
`sha256:1e879befe2b43618270cee6602dcae210c78b9c00b0179ba1fda3213275b04ee`, built
from this tree on the earlier runtime base `0a8c20f44` as commit `08b3134a8` and
companion `local-inference-lab/hyperflare-recipes` commit `8897d9ba` on `18c9055e`
via unpushed lock-pin commit `e758d766`): `flare run` loaded `27.7 GiB` of weights
in `2.6s`, allocated `62.8 GiB` (`9,969,664` KV tokens across `77,888` pages) at
`max_concurrency` `16` and `/v1/models` `max_model_len` `1048576`, served text and
256x256 PNG image completions (100 merged image tokens through `Windowed` staging),
and passed 3/3 passkey retrieval cells at `1,000,060` prompt tokens across depths
`0.1`, `0.5`, and `0.9`.

CPU validation after rebasing onto `8da73911d` (`4ed5d8756` and `8da73911d` touch
only HTTP tool-call ID bounds and two stock Triton/Inductor tests):
`cargo test --no-fail-fast --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server`
passed `1,810` tests on this branch versus `1,797` on pristine `8da73911d`
(including wire round-trip for profile 11, `Windowed` tensor staging, `FLAREIMG\x01`
decoding, cached window-plan value mismatch recomputation, and
`native_pixels_match_canonical_transformers_processor` rerun with a Python
environment providing `MuseGlimmerImageProcessor`), and `pytest tests/preparation tests/cli`
passed `1,157` tests on both this branch and pristine `8da73911d` including
`tests/preparation/test_core_boundary.py` (`0` branch-only failures; `13` Rust
`engram` `io_uring` tests and `123` Python locked-memory/host-environment tests fail
identically on `8da73911d` and this branch under the host `8192 KiB`
`RLIMIT_MEMLOCK` cap). The `74` skipped Python tests (`tests.preparation.test_capture_cublas_workspace_cuda`,
`test_capture_order_cuda`, `test_core_snapshot`, `test_core_storage`,
`test_export_progress`, `test_gelu_storage`, `test_graph_local_scratch_cuda`,
`test_inductor_tuning_cuda`, `test_inductor_workspace_lifetimes_cuda`,
`test_memory_inventory`, `test_module_images`, `test_packed_weights_cuda`,
`test_peer_storage_cuda`, `test_prompt_catalog`, `test_recorded_export_graph_cuda`,
`test_runtime_core`, `test_runtime_dynamo`, `test_scratch_cuda`,
`test_storage_lifetimes_cuda`, `test_unavailable_resources`, and
`test_virtual_storage_cuda`) and `83` ignored Rust `helios` tests (CUDA device,
exported-core, checkpoint-tokenizer, and release-benchmark gates) recorded one per
entry in `docs/TODO.txt` did not run.

Signed-off-by: Ray Dollete <ray@raydollete.com>
Design-Signed-Off-By: Gemini 4 Carbon; design-review=2e5b
