# Muse Glimmer Principle 14 Provenance (`attention.py`, `decoder.py`, `vision.py`)

## Background

Principle 14 of `docs/design-review.md` (`44f59df5` in `NVIDIA/hyperflare-inference`, `cd289546` in `local-inference-lab/hyperflare-recipes`) prohibits Claude Opus, Fable, Sonnet, and Haiku authorship of low-level CUDA kernels and changes to model fusion and GPU execution optimizations (projection packing, fused arithmetic, stream overlap, and scratch aliasing in optimized model paths), including generated changes incorporated through another contributor or agent.

In the pre-split fork history recorded in `evidence/authorship.md`, `hyperflare_recipes/recipes/muse_glimmer_nvfp4/{attention,decoder,vision}.py` carried `Co-Authored-By` and `Design-Signed-Off-By` trailers from Claude Fable 5.1, Claude Fable 5.2, and Claude Opus 5.5.

## Clean-room re-authoring by Gemini-4-Carbon

On 2026-11-29, Gemini-4-Carbon deleted the carried `attention.py`, `decoder.py`, and `vision.py` files from `/home/rjdollete/models/.cache/glimmer-split/recipes` without reading them and authored replacement implementations from canonical specifications and upstream non-Claude modules:

1. **Canonical model semantics and checkpoint metadata**
   - Hugging Face Transformers `transformers.models.muse_glimmer.modeling_muse_glimmer` and `configuration_muse_glimmer` (`MuseGlimmerTextAttention`, `MuseGlimmerTextDecoderLayer`, `MuseGlimmerVisionModel`, `MuseGlimmerVisionAdapter`, `MuseGlimmerModel.get_image_features`).
   - Checkpoint configuration and safetensors index from `original-el8/Muse-Glimmer-30B-NVFP4/config.json` and `model.safetensors.index.json`.
2. **Upstream non-Claude components and sibling recipes (`18c9055e`)**
   - Verified via `git log` trailers on `18c9055e` to have zero Claude authorship: `hyperflare_recipes/recipes/muse_spark/{attention,decoder,pool}.py`, `hyperflare_recipes/recipes/gemma4/{attention,decoder}.py`, `hyperflare_recipes/recipes/qwen38/vision.py`, `hyperflare_recipes/recipes/qwen38_dense/decoder.py`, and `hyperflare_recipes/components/{collectives,embedding,linear,mlp,paged_attention,paged_generation,paged_resume,parallel_draft,varlen_attention,vocabulary,window_attention}.py`.
3. **Recipe integration interfaces**
   - Preserved public module boundaries consumed by `bootstrap.py`, `contract.py`, `dflash.py`, `model.py`, `vision_state.py`, `weights.py`, and `tests/recipes/muse_glimmer_nvfp4/`, including `PreparedDecoder.auxiliary` read during preparation by `components/paged_generation.py` and `components/parallel_draft.py`.
   - Introduced no custom CUDA C++, PTX, CuTe DSL, or Triton kernels, and composed upstream `b12x` and `hyperflare_recipes/components/` operators directly.
