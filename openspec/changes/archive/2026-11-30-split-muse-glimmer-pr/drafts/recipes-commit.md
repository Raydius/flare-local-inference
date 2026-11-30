recipes: add Muse Glimmer 30B W4A4 multimodal recipe with DFlash2 speculation

`original-el8/Muse-Glimmer-30B-NVFP4` (`b47e1e9f`) and its DFlash2 drafter
`z-lab/Muse-Glimmer-30B-DFlash2` (`b54ffdd1`) have no preparation recipe in
`local-inference-lab/hyperflare-recipes`. Preparing single-GPU SM120 runtime cores
up to `1,048,576` context tokens with multimodal vision and width-16 DFlash2
speculation requires composing circular sliding-window and paged full-attention
FP8 E4M3 KV state with Muse Glimmer's separate sigmoid attention-gate projection,
dense SwiGLU MLP, 50-layer windowed vision encoder, and ModelOpt W4A4 NVFP4
quantization. Registering the checkpoint under `muse-glimmer-30b-w4a4` (while
keeping served model name `Muse-Glimmer-30B`) distinguishes uniform 4-bit weights
and 4-bit input activations from mixed-precision NVFP4 checkpoints such as
`NVIDIA/hyperflare-inference#192`.

Prerequisite: companion runtime PR `NVIDIA/hyperflare-inference#229` adds
`MUSE_GLIMMER_IMAGE_PREPARATION = 11` and `WINDOWED_IMAGE_LAYOUT = 11` to
`runtime_core.proto` and Helios. This PR leaves `pyproject.toml` Ignition sources
and `uv.lock` unchanged on `18c9055e`, so `muse_glimmer_nvfp4/contract.py` and
`muse_glimmer_nvfp4/frontend.py` import only after `NVIDIA/hyperflare-inference#229`
merges and `uv.lock` advances.

Before this change, `hyperflare-recipes` had no `muse_glimmer_nvfp4` package, and
`hyperflare_recipes/recipes/gemma4/config.py` kept a private ModelOpt `config_groups`
parser. This commit adds `hyperflare_recipes/components/modelopt.py` (`matches_pattern`
and weights-only `modelopt_nvfp4_layers`), switches `gemma4/config.py` to it with
`tests/recipes/test_gemma4.py` untouched, and enforces static 4-bit group-16
`input_activations` in `muse_glimmer_nvfp4/config.py` before constructing its layer
map. It adds `hyperflare_recipes/recipes/muse_glimmer_nvfp4/` (15 files), registers
`RECIPE` in `hyperflare_recipes/recipes/__init__.py` and `pyproject.toml`
package-data, widens `muse_spark/{contract,frontend}.py` with optional `vision`,
`frontend`, and `patch` parameters, and adds `hyperflare_recipes/reference/muse_glimmer.py`,
`docs/model-preparation.md` documentation, and CPU/CUDA test suites.

To satisfy principle 14 of `docs/design-review.md`, `attention.py`, `decoder.py`,
and `vision.py` were re-authored clean-room by Gemini 4 Carbon from canonical
Hugging Face Transformers `muse_glimmer` modules and upstream non-Claude
`muse_spark/` and `components/` operators without reading or incorporating
Claude-generated optimization code. Muse Glimmer retains its own `attention.py`
because `muse_spark/attention.py` binds metadata and scratch at construction rather
than per call, so sharing one module requires refactoring `muse_spark` first
(recorded in `docs/TODO.txt`).

`PreparedDecoder.auxiliary` in `decoder.py` stays because
`components/paged_generation.py` and `components/parallel_draft.py` read
`decoder.auxiliary` during preparation, and the recipe-local `DraftConfig` in
`draft_config.py` stays because shared `DFlash2Config.from_dict` in
`components/dflash2_geometry.py` requires `output_multiplier == 1.0` without
softcapping whereas Glimmer's drafter applies `0.19611613513818404` and softcap
`20.0`. `recipe.py` always downloads the pinned drafter when speculation is
enabled, `bootstrap.py` defaults `context` from `RECIPE.context`, and sampling
defaults (`temperature=1.0`, `top_p=1.0`, `top_k=-1`) are declared directly for
this recipe.

Expected effect: existing recipes and `uv.lock` are unchanged until the runtime
prerequisite merges and the lock advances. Measured result on core
`gb202-tp1-202611300932` (exported on an NVIDIA RTX PRO 6000 Blackwell Workstation
Edition SM120 96 GB GPU from image `local/flare-ignition:08b3134a-e758d766`,
digest `sha256:1e879befe2b43618270cee6602dcae210c78b9c00b0179ba1fda3213275b04ee`,
built from runtime commit `08b3134a8` on earlier runtime base `0a8c20f44` (before
`NVIDIA/hyperflare-inference#229` rebased onto `8da73911d`) and this tree
(`8897d9ba`) via unpushed lock-pin commit `e758d766` with FlashInfer `86c9f67a` and
`flashinfer-gdn-head-ratio.patch`): `ignition export` downloaded the pinned
`z-lab/Muse-Glimmer-30B-DFlash2` drafter, tuned `579` `b12x` plans in `491.4s`,
compiled `123` Inductor forwards in `4,499.8s`, warmed and captured `165` CUDA
graphs, and exported `gb202-tp1-202611300932`; `flare run` reported `/v1/models`
`max_model_len` `1048576` at `max_concurrency` `16` (`9,969,664` KV tokens),
returned coherent text and 256x256 PNG image replies (`6.52` accepted drafts per
width-16 round on batch-1 smoke prompts), and passed `3/3` passkey retrieval cells
at `1,000,060` prompt tokens across depths `0.1`, `0.5`, and `0.9`.

CPU validation on recipes commit `8897d9ba` (with Ignition installed from runtime
commit `08b3134a8`) against pristine base `18c9055e`: `pytest` across
`tests/recipes/muse_glimmer_nvfp4`, `tests/frontend/test_muse_glimmer.py`,
`tests/preparation/test_quantization.py`, `tests/recipes/test_gemma4.py`,
`tests/cli`, `tests/preparation/test_frontend_metadata.py`, and
`tests/recipes/test_vision_scratch.py` passed `819` tests on `8897d9ba` versus
`730` on `18c9055e` with `0` branch-only failures (`23` unrelated CLI/environment
cases fail identically on `18c9055e` and `8897d9ba`). Only one quantized checkpoint
(`original-el8/Muse-Glimmer-30B-NVFP4`) is registered because `nvidia/Muse-Glimmer-30B-NVFP4`
uses incompatible mixed FP8/W4A16 quantization. The `29` skipped CPU-suite tests
(`test_native_muse_glimmer_chat_matches_checkpoint`, `13` uncached
`test_frontend_metadata` cases, `5` uncached `test_gemma4` template cases,
`test_config` pinned-checkpoint check, `test_draft_weights` CUDA load check, and
the four `*_cuda.py` Glimmer suites `test_attention_cuda`, `test_dflash_cuda`,
`test_reference_cuda`, and `test_vision_cuda`) recorded in `docs/TODO.txt` did not
run as standalone pytest targets.

Signed-off-by: Ray Dollete <ray@raydollete.com>
Design-Signed-Off-By: Gemini 4 Carbon; design-review=6fcc
