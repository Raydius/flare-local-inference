# Raydius fork: patch notes

This fork carries local changes on top of
[NVIDIA/flare-local-inference](https://github.com/NVIDIA/flare-local-inference) (GitHub now redirects it to `NVIDIA/spark-local-inference`).
`deploy` (this branch) is the patch stack plus the DFlash2 and Elephant-1 work merged above it; `main` mirrors upstream unchanged.
Stack base: upstream `c915b5f0` (2026-11-26), 27 commits past tag `v0.3.2`, which is upstream's newest tag. Since `17bb3c4a` upstream keeps model recipes, reusable model components, reference models and qualification drivers in a second repository, so the fork is two repositories: this core fork, and the recipes fork [Raydius/hyperflare-recipes](https://github.com/Raydius/hyperflare-recipes), built on upstream recipes `7d70e230`, whose lock names one commit of this repository. Patches below that say "recipes fork" have their code there, under `hyperflare_recipes/` and `qualify/`. Upstream has carried its own Flash Next DFlash2 (`d68ed8f5`, `--speculative-method dflash2`) since 2026-11-04; the fork's own recipe for it, `qwen38_dflash`, was retired on 2026-11-10 and Qwen 3.8 DFlash2 packages are exported through upstream's path.
History: 2026-11-26: Rebased onto `c915b5f0`, 27 commits past `v0.3.2` (`27716185` replaces the rebuild record with a preparation manifest of scoped parameters, `1e78f080` and `e30d55db` calibrate GPU confidence forecasts per request, #504 adds lossless KV-cache checkpoint compression, off unless `--lossless-kv-compression` or `[prefix_cache] compression` selects it, `84ac035c` removes `--collective-tuning` and the offline ladders, `d0adb958` adds `--row-shard-prefill`, `0a4a6eb1` bounds an index's `total_size` from below, #431 and #507 extend persistent workers, #532 aligns the compute green context, design checklist digest `eb2f`), with the recipes fork replayed onto upstream recipes `7d70e230` (10 commits: #18, #21 and `a2746f49` fuse query and key normalization and rotation in both Qwen recipes and add terminal prefill graphs, `be1a9a11` removes the collective settings from every recipe, the Nemotron-3.5 recipe); 8 of 152 core commits and 18 of 80 recipes commits conflicted and kept both sides on upstream's structure; the commit that pinned FlashInfer `49efc285` and three lock-only recipes commits were dropped; upstream's `total_size` bound replaces the fork's check for Muse Glimmer's index, the copy-depth exclusion sits inside upstream's calibration loop, the preparation manifest lists rope scaling, and the fork-only recipes stopped passing the removed collective settings; the FlashInfer pin was re-cut on `0d48af53` as `Raydius/flashinfer@675984cd`, which contains upstream's FP32-gain fix for the prepared grouped RMSNorm kernel (`c3ab1d04`), and the `gdn-head-ratio` image patch applies unchanged; no patch retired. 2026-11-25: Rebased onto `c0c4f798`, upstream `v0.3.2` (64 commits: `da037284` and `17bb3c4a` move Ignition's recipe, reference and model-component packages, `qualify/` and the model tests to the recipes repository as `hyperflare_recipes/`, #430 adds persistent workers on Green Contexts, `e091689b` adds the optional `TerminalPrefill` graph, #414 seeds each request's host acceptance estimate from earlier requests, #405 treats declared markers as controls, `1bf68649` inverts the recipe registries and consolidates `PreparationConfig` with a rebuild record of export arguments, #386 adds image input for Qwen3.8 27B, #456 requires the locked Transformers release, design checklist digest `eb2f`); the stack was replayed onto `da037284`, where both trees are still in core, then divided by path into 136 commits here and 74 in the recipes fork on upstream recipes `07d7bb3`, with every changed path's content proven to be in exactly one of the two; 41 commits conflicted in the replay onto `da037284`, and 20 core commits and one recipes commit in the replays onto the two bases; each kept both sides on upstream's structure, and the fork's per-model sections of `docs/model-preparation.md` and its recipe entries of `docs/TODO.md` moved to the recipes fork with upstream's; four commits were dropped as superseded and three patches retired (image input for the dense Qwen recipe, the `kv_tile_ranges` call, the locked Transformers acceptance); the persisting L2 bound, the copy-depth attribution and the rebuild record were fitted to upstream's new mechanisms; the FlashInfer pin was re-cut on `0aa01681` as `Raydius/flashinfer@d73da5c4`, and the `gdn-head-ratio` image patch applies unchanged. 2026-11-19: Rebased onto `ba42481a` (15 commits: #396 keeps request-written token spellings literal in Jinja prompts, #401 ends the Selene rank restore channels only after every window is assembled, #400 counts host-cache hits and reused tokens when a restore succeeds, #399 warns when a prefix-cache pool has no local host tier to cascade from, #392 counts pool put-grant pages from the accepted record, #368 prints checkpoint source rejection reasons on rank zero, #367 ends the Compile model forwards phase as failed when compilation fails, FlashInfer re-pinned to `598c8547` with the GLM decode-pooling negative-slot and multi-peer PCIe collective fixes, design checklist digest `1af4`); three commits conflicted and kept both sides on upstream's structure — the FlashInfer pin, the `docs/TODO.txt` rename with upstream's six new entries folded into `docs/TODO.md`, and Muse Glimmer's `bracketed_prompt` helper ported onto upstream's token-id-based rewrite of `expand_prompt` — no commit dropped; the FlashInfer pin was re-cut on `598c8547` as `Raydius/flashinfer@cf1ac676a`, carrying only stub rejection and the `compile_compress` program cache, and the `gdn-head-ratio` image patch was re-cut on `598c8547` as `a2f9c47a0`; no patch retired. 2026-11-18: Rebased onto `1a532755` (81 commits: #289 bounds history proposals by logical lane length, checkpoint-work estimation without quoting snapshot storage and quoted-work sizing of ordinary and mixed prefill graphs, `80c97c50` passes mutated dtype-viewed temporaries to storage calls through their owner, 16-bit PNG and GIF input with Pillow-equivalent conversion, the Selene pool series, FlashInfer re-pinned to `2cce3e67`, design checklist digest `1af4`); five commits conflicted and kept both sides on upstream's structure — the FlashInfer pin, the `docs/TODO.txt` rename with upstream's four new entries folded into `docs/TODO.md`, the opaque-write copy pair retired against upstream's `_lower_storage` rewrite with its reproducers kept, and the code_edit benchmark where the fork's file already subsumes upstream's `be4ff01e` — one commit dropped with its `AGENTS.md` link subsumed by the rename's resolution, upstream's #289 made the fork's `packing.rs` lane-length change independently so only the fork's comment remains, and the FlashInfer pin was re-cut on `2cce3e67` as `Raydius/flashinfer@be90bff55`, carrying only stub rejection and the `compile_compress` program cache; no patch retired. 2026-11-15: Rebased onto `6b68b9b4` (75 commits: KV and capacity fixes #253, #286 and #285, native MXFP8 DFlash2 draft bodies (#291), the one-layout DFlash2 embedding binding (#250), Inductor-planned model temporaries with forwards that take their metadata per call, Inkling 2 Small NVFP4, prefix-cache reuse under resource pressure (#298), least-recently-used host prefix reclaim (#302), FlashInfer pinned to `4fd836dc`, design checklist digest `ed22`); 27 commits conflicted and kept both sides on upstream's structure, Muse Glimmer's image-preparation number moved from 10 to 11 beside Inkling's padded grid, Muse Glimmer moved onto the per-call forwards with its own attention module, the retired `qwen38_dflash` recipe's mixed-round hooks were dropped, and no patch retired. 2026-11-10: Rebased onto `e774a468` (48 commits: the terminal binary moved to `flare-cli/` over a shared `flare` library with a Windows desktop, packages renamed cores (`runtime_core`, `core_storage`), Kimi K3.1 and its DFlash2, exports that retain no CUDA graph templates, `--mtp-only`, `--force-moe-decode-a16`, FlashInfer pinned to `85ea6e76`); twelve commits conflicted and kept both sides on upstream's structure, one carry commit follows the renames, the opaque-write copy rule and the FlashInfer MoE fragment guard retired. 2026-11-04: Rebased onto `585159c9` (60 commits: ABI 6 package-defined completion capacity, sixteen-token completions, DFlash2 compact prefill + window staging, QAD draft quantization, warmup mapping reuse #154, Selene host tier, FlashInfer pinned to `560fef16`); one conflict (`flare/src/main.rs`) kept both sides; no patch retired. 2026-11-02: Rebased onto `6fa01a49` (61 commits: Muse Spark, Qwen3.8-27B DFlash2 through shared `components/dflash2.py`, vocabulary-parallel sampling #135, collective ladder, FlashInfer floated to `@main`); two conflicts (`planning.py`, `test_models.py`) kept both sides; no patch retired.
Maintenance workflow: [FORK.md](FORK.md).

Published builds: the serving image `ghcr.io/raydius/hyperflare-inference:<version>`, built from this branch by `.github/workflows/container.yml` on each `vX.Y.Z` or `vX.Y.Z-rN` tag ([docs/container.md](docs/container.md#publish); `-rN` is fork revision N of upstream release `X.Y.Z`, [docs/release.md](docs/release.md#release-tags)), and the prepared Qwen 3.8 core [`raydollete/Qwen3.8-Flash-Next-HyperFlare-A16-Abliterated-1M`](https://huggingface.co/raydollete/Qwen3.8-Flash-Next-HyperFlare-A16-Abliterated-1M), which runs on that image. Revision `v0.3.2-r2` is built on upstream `c915b5f0`, which is 27 commits past upstream tag `v0.3.2`, with the recipes fork on upstream recipes `7d70e230`; the tag names `v0.3.2` because it is upstream's newest tag and an ancestor of that commit.

"Still needed" is judged against upstream `c915b5f0`, the stack base, and for patches in the recipes fork against upstream recipes `7d70e230` installed with that core. Each active patch carries a verdict on this base: kept, or adapted when it was also fitted to a mechanism upstream added. None of the active patches' features is present upstream: `--generation-defaults` and serving overrides, `RopeScaling` and `--rope-parameters`, the `muse_glimmer_nvfp4` recipe, history-draft copies on parallel-draft rounds, `--recipe` / `--draft-model`, the `elephant1` recipe, block-end markers and text prefill spans, a persisting L2 cache limit bounded by the serving device, DSpark drafting and rope scaling for the dense Qwen recipe. The checks that have not run on this base are in [docs/TODO.md](docs/TODO.md) and the recipes fork's [docs/TODO.txt](https://github.com/Raydius/hyperflare-recipes/blob/deploy/docs/TODO.txt).

## Active patches

- **`patch/00-fork-tooling`** — added 2026-10-20
  - What it does: [FORK.md](FORK.md) and `scripts/fork/{sync,rebase}.sh`: the patch-stack workflow for both forks; the scripts act on the repository of the working directory. `sync.sh` keeps a fork tag whose name upstream uses for another commit, reports it, and still fast-forwards `main`; its drift report measures against upstream release tags and ignores the fork's `-rN` tags. Never upstreamed
  - **Still needed:** Yes, adapted — `c915b5f0` has no `FORK.md` or `scripts/fork/`; without the tag handling the sync stops at `git fetch --tags`, because upstream's `v0.2.3` and the fork's name different commits
- **Serving image published to GHCR** — added 2026-11-16 · Release (`.github/workflows/container.yml`)
  - What it does: On each `vX.Y.Z` or `vX.Y.Z-rN` tag on `deploy`, builds the repository's `Dockerfile` with the version stamped by `scripts/set_release_version.py`, pushes `ghcr.io/raydius/hyperflare-inference:<version>` (the tag name without its `v`) and `:sha-<commit>`, then pulls the `sha-` tag back and requires `flare --version` to report the tag and `flare run --help` to list `--generation-defaults`, `--max-context-tokens` and `--chat-template`. The container and release workflows refuse any other tag name, including numbers with leading zeros, before a version is resolved, and `scripts/set_release_version.py` refuses the same strings. A manual run on a version tag rebuilds that release; on a branch it pushes only `:sha-<commit>` at version `0.0.0`
  - **Still needed:** Yes, adapted — upstream publishes no serving image, and `c915b5f0`'s release workflow and stamping script accept `vX.Y.Z` only. Neither workflow has run on GitHub from a revision tag ([docs/TODO.md](docs/TODO.md))
- **`patch/01-generation-defaults`** — added 2026-10-21 · Serving
  - What it does: `flare run --generation-defaults <JSON>` merges sampling keys, `max_new_tokens` and `chat_template_kwargs` into the package's server config (unknown key or out-of-range value is a startup error naming it). Packages keep loading
  - **Still needed:** Yes, kept — the `flare` binary built from unpatched `c915b5f0` lists no `--generation-defaults`, and no source under `flare-cli/src` or `flare/src` there names `generation_defaults`
- **`patch/03-context-and-chat-template`** — added 2026-10-21 · Serving
  - What it does: `flare run --max-context-tokens <N>` lowers the per-request context (`max_sequence_tokens`); above the package's prepared context, or off its page size, is a startup error naming both. `flare run --chat-template <FILE>` replaces the package's `chat_template` asset with the file (hashed at startup); a package with no Jinja frontend is a startup error. The package file is never written
  - **Still needed:** Yes, kept — the `flare` binary built from unpatched `c915b5f0` lists neither flag (`--kv-cache-limit context` caps KV capacity, not the per-request context)
- **`patch/06-qwen38-yarn-declaration`** — added 2026-10-21 · Prepared (`ignition/`; the alias and rotary tables in the recipes fork, `hyperflare_recipes/recipes/qwen38`)
  - What it does: Johannes Bertens's `ec0a64f2` ([`pr-yarn4`](https://github.com/JohannesBertens/flare-local-inference/tree/pr-yarn4)), cherry-picked unchanged: `RopeScaling` declaration (factor, original context, beta_fast/beta_slow), YaRN frequency-only interpolation of the Qwen3.8 rotary tables, the `qwen3.8-flash-yarn4` alias (1,048,576 tokens), and plan/identity/limits derived from the declared context. The alias shares its repository and revision with the unscaled alias, so a core's rebuild record carries the scaling as `--rope-parameters`. No Helios or package-format change
  - **Still needed:** Yes, adapted — until [PR #212](https://github.com/NVIDIA/spark-local-inference/pull/212) merges; `c915b5f0` has no `RopeScaling`, `Checkpoint.context` or `Plan.declared_context`, and its preparation manifest names a checkpoint by repository and revision alone; the fork's manifest also lists the scaling as deployment-scoped `rope_scaling.*` parameters
- **`patch/07-rope-parameters`** — added 2026-10-22 · Prepared (`ignition/cli`)
  - What it does: `ignition export` / `ignition debug-serve` `--rope-parameters <JSON>` applies `patch/06`'s scaling to any resolved checkpoint, as a Hugging Face / vLLM YaRN `rope_parameters` object (`factor` required; `original_max_position_embeddings`, `beta_fast`, `beta_slow`, `max_position_embeddings` optional). `mscale` / `attention_factor` / unknown keys are refused; recipes that declare no rope scaling refuse the flag. A core's rebuild record carries the flag. Not forwarded to multi-host peer ranks. On this base a Flash Next core exported with factor 4 over 262,144 tokens (8 sequences, DFlash2 draft from a local folder, MXFP8 draft head, A16 decode) serves a 1,048,576-token context and answered text, multi-turn and image requests; its preparation record holds `--rope-parameters`, `--recipe` and `--draft-model`. No core has been prepared from recorded arguments, and no request longer than 262,144 tokens was sent to it
  - **Still needed:** Yes, adapted — until [PR #212](https://github.com/NVIDIA/spark-local-inference/pull/212) merges; on unpatched `c915b5f0` the flag is an unrecognized argument (PR #212's `ignition bench` forwarding fix `2ca523b2` is carried on `deploy` as a separate commit above the stack, not inside `patch/07`; it retires with `patch/07`)
- **Muse Glimmer recipe `muse_glimmer_nvfp4` (`9834def8`, `85463f36`, `37f3613d`, `c4f4fa7c`, `8fe522a3`, `d77a2055`, `906ee060`)** — added 2026-11-06 · Prepared (recipes fork, `hyperflare_recipes/recipes/muse_glimmer_nvfp4`)
  - What it does: Serves `original-el8/Muse-Glimmer-30B-NVFP4` (alias `muse-glimmer-30b-nvfp4`) on one GPU at TP1: W4A4 NVFP4 decoder projections with a BF16 head, up to four images per request, eight concurrent requests by default and sixteen at `--max-concurrency 16` with 128 packed verification rows (served at 16 on one RTX PRO 6000: 57.3 GiB of KV, 9,076,736 tokens), and a declared 1,048,576-token context over the native 131,072 (no rope scaling; the sliding layers stay bounded at 2,048). Drafting uses the `z-lab/Muse-Glimmer-30B-DFlash2` block drafter (pinned `b54ffdd1`) at 15 draft tokens; `ignition export --draft-model` supplies the drafter offline. Passkey retrieval at 1M: 14 of 15 cells within a 256-token cap, the 15th at 1,024
  - Image profile number and forwards: the recipe's image profile is `ImagePreparationKind` 11 and `ImageSettings` field 11, because upstream's Inkling padded grid holds 10. A Glimmer core exported before 2026-11-15 records 10; a hand-run `flare run` of it on a binary built from `1a532755` or later is not rejected, reads the profile as the padded grid, and gives invalid image results, so such a core stays on the image that exported it. The text and draft forwards take their metadata per call: Glimmer's attention is its own module (`muse_glimmer_nvfp4/attention.py`), `muse_spark/attention.py` is upstream's text, Muse Spark's `contract.prepare` and `frontend.runtime_assets` take optional arguments that default to upstream's behavior, and the draft path uses upstream's shared `DFlash2Preparation`. Both numbers are free upstream: `c915b5f0`'s Protobuf schema ends each list at 10. The recipe's tests in `tests/recipes/muse_glimmer_nvfp4` passed on SM120 on upstream `1a532755` and have not run on `c0c4f798` or `c915b5f0`: attention parity under graph replay with synthetic weights, and, against the checkpoint and its DFlash2 drafter on a 96 GB GB202, vision parity, the text reference comparison and the width-16 draft round
  - **Still needed:** Yes, kept — upstream recipes `7d70e230` lists no `muse-glimmer-30b-nvfp4`; until [PR #229](https://github.com/NVIDIA/spark-local-inference/pull/229) merges (it carries the recipe rebased on `972e28e4`, without this fork's compilation lowering, the renumbering, or the per-call forwards). On this base a core exported at 16 sequences with the DFlash2 drafter on an RTX PRO 6000 (1,048,576-token context, 9,871,360 KV tokens) answered a text request, a three-turn chat and an image request, with draft rounds at width 16; throughput and passkey retrieval are not measured on this base
- **Elephant-1 recipe `elephant1` (`2e8f5d58`, `c2f2d052`, `e65c6c30`, `8797f6db`)** — added 2026-11-16 · Prepared (recipes fork, `hyperflare_recipes/recipes/elephant1`, `hyperflare_recipes/components`)
  - What it does: Serves `baselabs/elephant-1` (alias `elephant-1-9b`, served name `Elephant-1`), a text-only Qwen3.5-9B decision model, inside 12.5 GB: preparation packs the BF16 body projections to NVFP4 W4A16 (`pack_body_nvfp4` in `hyperflare_recipes/components/weights.py`) and keeps the embedding, head, norms and Gated DeltaNet scalars in BF16; the 333 vision tensors are skipped and image inputs refused. Context 16,384 tokens, concurrency up to 4. A decision is read with Completions `max_tokens: 1` and `logprob_token_ids` naming the option letters. The shared Gated DeltaNet buffers and the dense Qwen decoder take their widths and query format from each model's head counts and cache. Preparation needs the FlashInfer GDN head-ratio patch below. Core `gb202-tp1-202611200624` (exported on GB202 at concurrency 4 before the move to `c0c4f798`) serves on an RTX 5060 Ti in 11,596 MiB (12.16 GB), and the concurrency-2 core `gb202-tp1-202611171634` in 10,428 MiB; that card is in no Flare hardware platform list
  - **Still needed:** Yes, adapted — upstream recipes `7d70e230` has no Elephant-1 recipe and sizes its Gated DeltaNet buffers for 48 value heads. The recipe composes upstream's dense Qwen decoder as changed by upstream's image input (`32009ad1`); a core exported on this base at concurrency 4 on an RTX PRO 6000 returns finite option log-probabilities for 158 rendered decision probes and picks the same option as the core served before the move to `c0c4f798` on each of them (mean absolute probability difference 0.0021); the comparison with the vendor runtime has not run on this base ([docs/TODO.txt](https://github.com/Raydius/hyperflare-recipes/blob/deploy/docs/TODO.txt))
- **Elephant-1 trained block mask (`5acb610d`, `6d67fd70`)** — added 2026-11-17 · Serving (`helios/`) and Prepared (recipes fork, `hyperflare_recipes/recipes/elephant1`)
  - What it does: A prepared contract may declare a block-end marker (`FrontendContract.block_end_marker`, field 11). Helios splits a prompt holding the marker once into two atomic prefill spans, serves a prompt without it causally, and refuses one holding it more than once; spans travel in the request spec, no prefix-cache key exists inside a span (a hit there falls back to an earlier checkpoint), and the end of the first block becomes a checkpoint boundary. A preempted request keeps its generated tokens in the last block. `PreparedVarlenAttention` takes optional key segment lengths. The `elephant1` recipe runs its eight full-attention layers under the checkpoint's trained two-block mask with a 16,384-token prefill chunk. Against the vendor runtime the served core agrees on 0.956 of argmax answers with a 0.021 mean probability delta (0.924 / 0.037 with every layer causal), short of the 0.01 precision bound for the packed core (`qualify/results/elephant1-decision-parity/`). `ignition debug-serve --direct` uploads no block distances and runs every prompt causally
  - **Still needed:** Yes, adapted — `c915b5f0` has no `block_end_marker` and no `RequestSpec::atomic_spans` (upstream declares spans only for image layouts on vision cores), and field 11 is free in its `FrontendContract`. A scheduler test keeps spans whole under upstream's `TerminalPrefill` graph; no core with both has been served
- **Persisting L2 cache limit bounded by the serving device (`9efef537`)** — added 2026-11-16 · Serving (`helios/`)
  - What it does: A core records the exporting card's persisting L2 cache size; Helios lowers it to the serving card's maximum on every context it configures: a context it creates, a retained primary context, and the worker and compute contexts of a persistent-worker partition. A core exported on an RTX PRO 6000 (25,165,824 bytes) loaded on an RTX 5060 Ti (20,971,520) before the move to `c0c4f798`; on `c915b5f0` the bound is covered by unit tests, and no core has been loaded on a smaller card ([docs/TODO.md](docs/TODO.md))
  - **Still needed:** Yes, adapted — `c915b5f0` passes the recorded size to `cuCtxSetLimit` on every context and never reads the device maximum; no PR yet
- **FlashInfer `flashinfer-gdn-head-ratio.patch` (Ignition image recipe, `vllm-env/build/flare-ignition/`)** — added 2026-11-16 · Prepared (image)
  - What it does: The b12x Gated DeltaNet prefill and decode operators accept two value heads per key head as well as three. Source: local FlashInfer branch `gdn-head-ratio` (`a2f9c47a0`, on `598c8547`), unpushed; it applies without offset to the locked revision `675984cd`. `build.sh` applies it to every image it builds, and a patch that no longer applies fails the build. The recipes fork's lock does not carry it, so `elephant1` preparation fails in an environment installed from the lock alone
  - **Still needed:** Yes, kept — FlashInfer `0d48af53` still requires three value heads per key head; until the locked revision contains the change. No FlashInfer PR yet; on that revision the patched operators ran at Elephant-1's geometry in one export and its served decision probes
- **DSpark drafting and DaisyRose-27B in the dense Qwen recipe (`4d91893d`, `c0cd13b4`)** — added 2026-11-19 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38_dense`, `hyperflare_recipes/components`)
  - What it does: `--speculative-method dspark` (or `speculative_method = "dspark"` in the configuration) prepares the block draft `RadixArk/Qwen3.8-27B-DSpark` (pinned `b9a5dbdf`) for `qwen38_dense`, beside the recipe's default `dflash2`: five noncausal draft layers reading target layers 5, 19, 33, 47 and 61, a rank-256 Markov bias, FP8 paged draft history beside the target's pages, and 0 to 7 draft tokens (DFlash2 keeps 15). The draft loads and stores through the shared DFlash2 components (`projector="dspark"` in `hyperflare_recipes/components/dflash2_weights.py`), whose declared weight fields include the draft's two Markov tensors. The recipe sits on upstream's dense image input, and its costs charge the vision encoder once, through `vision_bytes`. `--draft-head-quantization`, `--draft-body-quantization` and `ignition bench --speculation-study` are refused with DSpark. Declares `RadixArk/DaisyRose-27B-NVFP4` (pinned `c4d85c5d`), a fine-tune stored in the tensor layout of `nvidia/Qwen3.8-27B-NVFP4`, as `daisyrose-27b`. Qualified on an RTX PRO 6000 with one language-only core exported before the move to `c0c4f798`: 7 drafts at fixed width 8, 16 sequences, 1,048,576-token context, 3.29 accepted drafts per round over 619 rounds of chat traffic; the draft graphs match the eager reference `hyperflare_recipes/reference/qwen38_dense_dspark.py` on an RTX 5060 Ti. Throughput at fixed concurrency is not measured, and no DSpark core has been exported on `c915b5f0` (recipes fork: [docs/model-preparation.md](https://github.com/Raydius/hyperflare-recipes/blob/deploy/docs/model-preparation.md), [docs/TODO.txt](https://github.com/Raydius/hyperflare-recipes/blob/deploy/docs/TODO.txt))
  - **Still needed:** Yes, adapted — upstream recipes `7d70e230` lists no `daisyrose-27b` and its dense Qwen recipe declares no `dspark` method (upstream declares DSpark only for DeepSeek V4/V4.1, Kimi K3/K3.1 and MiniMax M3); no PR yet
- **Rope-scaled context for the dense Qwen recipe (`3e48c406`)** — added 2026-11-19 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38_dense`)
  - What it does: The dense decoder applies a declared `RopeScaling` (frequency-only YaRN) to its rotary tables, and `--rope-parameters` works for dense checkpoints. `daisyrose-27b-yarn4` declares factor 4 over 262,144 tokens, a 1,048,576-token context; the draft's own rotary is not scaled. The recipe's tuning identity takes the rope scaling, so scaled and unscaled preparations do not share kernel plans. A passkey probe (`qualify/long_context_passkey.py`) on a core served before the move to `c0c4f798` retrieved the key at depths 0.25 and 0.75 of prompts up to 1,009,836 tokens; quality past 262,144 tokens beyond passkey retrieval is not measured
  - **Still needed:** Yes, adapted — upstream's dense Qwen `PreparationConfig` refuses a context above 262,144 tokens and its tuning identity has no rope input
- **History drafts on the parallel-draft round (`95752d66`)** — added 2026-10-28 · Prepared (recipes fork, `hyperflare_recipes/components`)
  - What it does: `flare run --history-drafts` copies decoded-history tokens into parallel-draft (DFlash2) rounds through `substitute_copies` and the copy mask, as it already did for MTP. A/B at fixed-7 on a Qwen3.8 DFlash2 package of the retired `qwen38_dflash` recipe (2026-11-06, `qualify/results/dflash2-history-drafts/`, `2e91f176`): off 497.7 / 346.4 tok/s, on 380.7 / 341.6 tok/s (c1 / c8 `code_edit` medians; 52 % of copies accepted)
  - **Still needed:** Yes, kept — upstream recipes `7d70e230` has no `substitute_copies` and has history drafts only for MTP rounds. Upstream's `qwen38` DFlash2 path declares no copy inputs, so no Qwen 3.8 DFlash2 package takes the flag since `qwen38_dflash` was retired; `nemotron_h` and `mimo_v2` declare them
- **Copy-depth acceptance attribution (`6657f7e5`)** — added 2026-11-04 · Serving (`helios/`)
  - What it does: The scheduler routes each accepted depth of a round to the copy curve when its copy bit is set, and leaves that depth out of the host-wide acceptance population that seeds the MTP curve of later requests, so `--history-drafts` copies inflate neither the MTP/DFlash2 acceptance curve the packed-round allocator reads nor later requests' starting estimates
  - **Still needed:** Yes, adapted — `AcceptanceProfile::observe` at `c915b5f0` takes no copy mask (an upstream defect for MTP too; no PR yet), and upstream's population (`bc88d7e4`) takes every observed depth. The GPU confidence calibration upstream collects in the same loop (`1e78f080`, `e30d55db`) takes copied depths as upstream wrote it ([docs/TODO.md](docs/TODO.md))
- **`ignition export --recipe` / `--draft-model` (`2c8ba959`)** — added 2026-11-02 · Prepared (`ignition/cli`)
  - What it does: `--recipe` names the recipe that prepares a local checkpoint directory; `--draft-model` supplies a local draft folder. A core's rebuild record carries both: `--recipe` for every checkpoint-directory target, and `--draft-model` with the folder's name and no host path
  - **Still needed:** Yes, adapted — both flags are unrecognized arguments on unpatched `c915b5f0`. No two recipes share an architecture since `qwen38_dflash` was retired, so `--recipe` selects nothing: it confirms that the named recipe declares the directory's architecture
- **`--draft-model` for `qwen38` DFlash2 proposals** — added 2026-11-10 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38`; the plan field and the rebuild record in `ignition/`)
  - What it does: `ignition export --recipe qwen38` with speculative method `dflash2` loads the DFlash2 draft from the `--draft-model` folder (`config.json`, `model.safetensors`) and downloads the pinned `incoai/Qwen3.8-Flash-Next-DFlash2` snapshot only without the flag. With MTP proposals the flag is still refused ("loads no external draft")
  - **Still needed:** Yes, adapted — upstream's `qwen38` recipe always downloads the pinned draft, so an offline export or a draft other than the pin needs the folder; the recipes side is unchanged and the rebuild record now names the folder
- **FlashInfer pin `Raydius/flashinfer@675984cd`** — added 2026-10-29, re-cut 2026-11-15, 2026-11-18, 2026-11-19, 2026-11-25 and 2026-11-26 · Prepared (`pyproject.toml`; `pyproject.toml` and `uv.lock` in the recipes fork)
  - What it does: `local-inference-lab/flashinfer@0d48af53`, the revision upstream recipes `7d70e230` locks, plus one commit (branch `evict-planned-jits-0d48af53`): a compiler worker rejects a job whose result is an unresolved planning stub, and `compile_compress` memoizes through the program cache so its kernels are evicted with the rest. Upstream's own planned-JIT registry (`_PLANNED_TRITON_JITS`), which since `4fd836dc` also covers application (non-b12x) JITs, replaces the fork's registry, which is no longer carried. Upstream core names FlashInfer's `main` branch with no lock; this repository names the same revision as the recipes fork's lock
  - **Still needed:** Yes, adapted — on unmodified `0d48af53` the eviction case for application JITs passes, and the stub-rejection and `compile_compress` cases fail; all three pass on `675984cd`, as do the 32 cases of FlashInfer's `test_ordinary_rmsnorm_uses_affine_weight_without_offset` on an RTX 5060 Ti ([FlashInfer PR #67](https://github.com/local-inference-lab/flashinfer/pull/67), open; the `0d48af53` re-cut is pushed to the fork remote as branch `evict-planned-jits-0d48af53`, not to the PR)
- **Elephant-1 qualification tools** — added 2026-11-16 · Tooling (recipes fork, `qualify/`)
  - What it does: `elephant1_decision_parity.py` renders 160 decision probes by the vendor rules and compares a served core with the vendor runtime (OneJev `81ce62f`) in two stages, the mask and the storage precision; `--masks` scores mask ablations, and `core --reverse` with `report --recached` compares answers from an empty prefix cache with cached ones. `elephant1_block_attention_probe.py` checks the dense noncausal attention operator at Elephant-1's geometry and the prefill storage arithmetic. Results in `qualify/results/elephant1-decision-parity/` and `qualify/results/elephant1-mask-feasibility/`
  - **Still needed:** Yes, kept — fork measurement tooling, not upstreamed; not run on this base
- **DFlash2 qualification tools (`bee64b00`, `25640c8d`, `a75e845d`, `9f764425`, `d3919444`, `d77a2055`, `4f434bdb`)** — added 2026-10-28 · Tooling (recipes fork, `qualify/`)
  - What it does: `dflash2_acceptance.py`, `dflash2_served.py`, `dflash2_draft_sweep.py`, `dflash2_long_context.py` and their results: acceptance, served DFlash2-vs-MTP comparison, draft-count sweep, past-262k probe. `dflash2_served.py` and `dflash2_draft_sweep.py` accept only packages with eight request slots and mixed graphs, which are packages of the retired `qwen38_dflash` recipe; `dflash2_console_probe.py` and `dflash2_console_rate.py` run the same workload against a console-served package of any prepared concurrency (results: `qualify/results/dflash2-paths-c16/`). In those results, A16 decode (`force_moe_decode_a16`) added to upstream's `qwen38` DFlash2 path with the MXFP8 draft lowers `code_edit` from 555.9 to 518.7 tok/s at concurrency 1 and the 16-client aggregate from 1,231.2 to 1,152.0 tok/s, with non-overlapping ranges over three trials each, so the fork serves that path with A16 decode off. Earlier results of the retired recipe: served comparison `qualify/results/dflash2-served/`, draft sweep `dflash2-draft-sweep/`, history-drafts A/B `dflash2-history-drafts/`, requalification runs `dflash2-requalify/`, past-262k probe `dflash2-long-context/`. `long_context_passkey.py`: five-digit passkey retrieval over prompt length × depth, against a launched package or a running server (`--base-url`), reporting width-16 speculative rounds and accepted drafts per round
  - **Still needed:** Yes, kept — fork measurement tooling, not upstreamed; not run on this base

## Retired patches

- **Image input for the dense Qwen recipe (`1f486f63`, `751eeefc`)** — added 2026-11-19, retired 2026-11-25
  - What it did: `qwen38_dense` prepared the checkpoint's vision encoder with the Flash Next recipe's encoder (widened for the dense model's width), gave the decoder three-axis rotary positions with a stored per-request position offset, and accepted up to four images of at most 32 MiB per request; `--language-model-only` prepared no encoder
  - **Why retired:** Upstream `0d45b17a` (#386; `32009ad1` in the recipes repository) adds image input for Qwen3.8 27B to its dense recipe: `qwen38_dense` declares `max_images=4` on upstream recipes `07d7bb3`. The fork's two commits are not carried. The DaisyRose aliases and the DSpark method sit on upstream's declarations; an export with image input has not run on this base
- **FP8 paged prefill kernel call passes `kv_tile_ranges` (`c44217ca`)** — added 2026-11-19, retired 2026-11-25
  - What it did: Passed `None` for the last launch parameter of FlashInfer's SM120 FP8 paged prefill kernel, which attends each request's whole history, as FlashInfer's own wrapper does. Without it the first execution raised `TypeError: Expects 16 parameters`, so every dense Qwen export failed after compiling its forwards
  - **Why retired:** Upstream `db4ba3d3` (`ce095402` in the recipes repository) passes the trailing argument as `None` on the gated and ungated call in `hyperflare_recipes/components/paged_tma.py` and adds a test for paged TMA prefill. The fork's commit is not carried; the test's CUDA cases have not run on this base
- **Qwen preparation accepts the locked Transformers release (`c32bb51b`)** — added 2026-11-15, retired 2026-11-25
  - What it did: `qwen38`'s model-tree and MTP-module construction accepted the `transformers==5.23.0` distribution that the lock names, as well as a Git install of revision `1d9654e7`, which was the only accepted source before
  - **Why retired:** Upstream `173eb256` (#456; `069f7189` in the recipes repository) requires the locked release: `hyperflare_recipes/recipes/qwen38/checkpoint_schema.py` declares `TRANSFORMERS_VERSION = "5.23.0"`. The fork's commit is not carried
- **Mixed speculative export fixes (`ecb6c1dc`, `388d3d21`)** — added 2026-10-31, retired 2026-11-19
  - What it did: Built the packed mixed decoder with verification off and `sampler=False`, because verification mode aliased the sample rows to the hidden rows and rejected the mixed round's scratch, and emitted the proposal depth of mixed rounds with speculation
  - **Why retired:** Upstream closed [PR #211](https://github.com/NVIDIA/spark-local-inference/pull/211) on 2026-11-18 as superseded: `d68ed8f5` aliases the sample rows only when their shape equals the hidden rows' (never in a mixed round, so verification mode builds no sampler and aliases nothing, which is what `sampler=False` did), and `4a24d78a` derives the draft depth of speculative mixed graphs. The depth hunk had already folded into upstream's code; the decoder flag, the mixed-round call and the depth assertions in `tests/preparation/test_execution.py` now match `ba42481a`. On the retiring commit the Qwen mixed, execution, bootstrap, speculative-state, DFlash2 and parallel-draft CPU suites pass, and on GPU 1 `tests/recipes/test_qwen38_mixed_cuda.py` passes 24 of 24. Packages exported with the patch keep loading
- **DFlash2 recipe `qwen38_dflash` (`8046cf12`, fold `df9a23d1`, `05289f11`, `cd47b4d8`)** — added 2026-10-31, retired 2026-11-10
  - What it did: Served Qwen3.8-Flash-Next with the `incoai/Qwen3.8-Flash-Next-DFlash2` block draft through a recipe of its own: aliases `qwen3.8-flash-dflash2` and `qwen3.8-flash-dflash2-yarn4`, a pin of `local-inference-lab/Qwen3.8-Flash-Next-NVFP4-MXFP8-CSF-QAD@dc5b8ab2`, mixed prefill rounds embedding a DFlash2 draw, and history drafts on its rounds
  - **Why retired:** Upstream's `qwen38` recipe serves the same draft (`--speculative-method dflash2`). Measured at 16 sequences and a 1,048,576-token context on one RTX PRO 6000 (`qualify/results/dflash2-paths-c16/README.md`), the fork recipe reached 535.1 and 355.6 `code_edit` tok/s at concurrency 1 and 8 against 555.9 and 436.7 for upstream's path with the MXFP8 draft, held 909,312 KV tokens (the server refused a 1M prompt), and exported in 92 minutes against 28. Decode throughput during concurrent long prefill was not measured and is not a workload this fork needs. Lost with it: mixed prefill and history drafts for Qwen 3.8 DFlash2 packages, the QAD pin (that repository id now resolves to `qwen38` with MTP proposals unless `dflash2` is given), the tools `dflash2_tap_check.py` and `mixed_prefill_check.py`, and the CUDA parity check of the shared draft component against the reference on the pinned Flash-Next draft. Packages exported with the recipe keep loading
  - The hooks the fork had added to `ignition/recipes/qwen38/` (`mtp=` and `draft_windows=` in `state.py`, feature taps in `decoder.py`, feature buffers in `mixed_state.py`, `feedback=` in `speculative_state.py`) and the `"dflash"` projector entry in `ignition/components/dflash2_weights.py` are gone (2026-11-21): upstream rejected DFlash2 drafts inside mixed prefill rounds, so mixed rounds are MTP-only and DFlash2 serves with separate prefill and verification graphs. The `admission` and `draft_page_blocks` parameters of `PreparedParallelDraftRound`, their test, and the absorption and speculative-round hooks in `mixed_model.py` were removed with the move to upstream `6b68b9b4`, whose functional draft round cannot run them
- **Opaque-write copy rule (`80946209`)** — added 2026-10-31, retired 2026-11-10
  - What it did: Kept a captured copy as an invocation when it read storage an earlier opaque call wrote or its destination was written again later
  - **Why retired:** On upstream `e774a468` its five reproducers in `tests/preparation/test_aot.py` (opaque writes before ordinary reads, counts and ids written by copies for opaque readers, deferred-then-opaque ids, opaque partial writes feeding a count) and a case whose copy destination is read only after the graph all pass on GPU without the rule; upstream `fa0eadad` keeps the first group's copies in order, and the post-graph case is deferred by upstream and still publishes the opaque write. The reproducers stay as regression tests
- **FlashInfer MoE fragment guard (`49fe5449`, in the `Raydius/flashinfer` pin)** — added 2026-10-29, retired 2026-11-10
  - What it did: Flattened the dynamic MoE kernel's direct SFB fragment only when it was still nested, so `moe.decode` tuning stopped failing with `TypeError: Value after * must be an iterable, not int`
  - **Why retired:** FlashInfer #71 (`e239dfb3a`) guards both flatten sites and is in upstream's pin `85ea6e76`
- **`patch/02-graph-shared-memory`** — added 2026-10-21, retired 2026-10-22
  - What it did: On package load, raised a graph kernel's `MAX_DYNAMIC_SHARED_SIZE_BYTES` to the dynamic shared memory its captured node recorded. Fixed Ignition-prepared Qwen3.8-Flash packages failing `cuGraphAddKernelNode_v2` with `INVALID_VALUE` (43 prefill nodes at 57,600 B vs an exported 49,152)
  - **Why retired:** Upstream `37c87e1d` does the same: it raises a function's shared-memory allowance from its captured nodes
- **`patch/04-minijinja-empty-reverse-slice`** — added 2026-10-21, retired 2026-10-22
  - What it did: Vendored minijinja 2.24.0 with one fix: reversing an empty sequence (`[][::-1]`) rendered nothing instead of panicking. A chat template that splits off system messages and reverses the rest (froggeric's Qwen-Fixed-Chat-Templates) failed every request with a system prompt
  - **Why retired:** Upstream Helios now renders templates with its own Jinja VM, whose `slice` returns an empty list for `[][::-1]`; minijinja is only a test oracle
- **`patch/05-replace-cached`** — added 2026-10-21, retired 2026-10-22
  - What it did: `ignition run --replace-cached` kept only the current launch's package in the package cache, purging other snapshots and unreferenced blobs just before export
  - **Why retired:** Upstream `7d3331c5` removed `ignition run`
- **`ignition run` forwarding in `patch/01` and `patch/03`** — added 2026-10-21, retired 2026-10-22
  - What it did: `ignition run` forwarded `--generation-defaults`, `--max-context-tokens` and `--chat-template` to Flare
  - **Why retired:** Upstream `7d3331c5` removed `ignition run`; the `flare run` flags remain
- **FlashInfer `flashinfer-delta-prefill-source-dependencies.patch` (Ignition image recipe, `vllm-env/build/flare-ignition/`)** — added 2026-10-22, retired 2026-10-23
  - What it did: Declared `__b12x_source_dependencies__` for the delta-prefill compile factory's computed imports (FlashInfer `0765eaf1`), without which every Qwen3.8 preparation failed in "Prepare and tune kernels"
  - **Why retired:** Upstream's FlashInfer pin `9c9e94ef` (Flare `c922eb07`) declares the same four dependencies
- **FlashInfer `flashinfer-qsa-singleton-default.patch` (Ignition image recipe)** — added 2026-10-22, retired 2026-10-23
  - What it did: Kept QSA at its single `warps=2` configuration at the default autotune effort, because Ignition's Qwen3.8 QSA request had no benchmark and multi-candidate preparation failed
  - **Why retired:** Upstream `aca7888f` gives Ignition representative QSA tuning workloads, so the candidates race properly; keeping the patch would suppress that tuning
- **`patch/08-docker-context-templates`** — added 2026-10-22, retired 2026-10-26
  - What it did: Admitted `ignition/recipes/{qwen38,step5,kimi3}/assets/chat_template.jinja` into the Docker build context and copied them beside `helios/` in the build stage, because `helios/src/frontend/templates.rs` `include_str!`s them and upstream's `.dockerignore` excluded all of `ignition/` (since `947a5a6d`)
  - **Why retired:** Upstream `230c5b40` carries the template assets in its Docker context
- **`patch/09-forward-storage-fit`** — added 2026-10-27, retired 2026-10-28
  - What it did: A cached compiled forward whose shared-storage bases needed more bytes than the live allocation raised `BindingMismatch` and recompiled, instead of failing in `as_strided` (`setStorage … out of bounds`)
  - **Why retired:** Upstream `317c1ecc` binds compiled storage as regions and preserves storage mutations without cloning whole buffers, so restoring a cached forward onto a smaller allocation now succeeds: in-image on `local/flare-ignition:ec2f234d` (with the patch still applied, upstream `56f5702a`, FlashInfer `f91f257e` from `7c1a9fde`) the four-allocation cycle restores with correct outputs and recompiles `[1,1,1,1]` — the guard never fires and the patch's regression test (which asserted `[1,2,2,2]`) fails on the absence of recompiles alone
- **Warmup retention scoped to integrated GPUs (`026839f1`)** — added 2026-11-02, retired 2026-11-04
  - What it did: Kept warmup physical retention to integrated GPUs so discrete-GPU DFlash2 exports fit (export OOM after the `6fa01a49` rebase, cause upstream `a794c99d`)
  - **Why retired:** Upstream #154 pools retained mappings across compiled warmup; the 149-forward export fits without it (removed in `e6fc2ef6`)

---

<p align="center">
  <img src="docs/images/hyperflare.png" alt="Flare — ASCII wordmark above a supermassive solar flare" width="912">
</p>

> **Coding agents:** skip this README and read [AGENTS.md](AGENTS.md) directly.

NVIDIA Hyperflare is a local inference server for NVIDIA SM103/SM120/SM121 GPUs,
built for long conversations, coding agents, and repeated tool use. It runs
models distributed as signed **cores**. A core contains the model's weights,
compiled GPU code, CUDA graphs, and memory layout.

On a machine with compatible GPUs and an NVIDIA driver, `flare run <core>`
starts the server without Python or the CUDA toolkit. See the
[serving quickstart](QUICKSTART.md) for a single machine or a cluster managed
through Orbit.

## Architecture

Perhaps the easiest way to understand Hyperflare's architecture is to consider
the relationship between an operating system kernel and a compiled application.

In this analogy, the model core is the application and the inference engine
is the kernel. The engine loads GPU machine code, maps buffers into
virtual memory, schedules work, and handles I/O.

| Role | Linux (for example) | Hyperflare |
| --- | --- | --- |
| System services provider | Linux kernel | Helios inference engine |
| Build tools | Any toolchain that produces a compatible ELF executable | Any toolchain that produces a compatible [model core](docs/core-format-design.md) |
| Program distributed to users | ELF executable | Signed model core |
| Exact virtual memory map | [ELF program headers](https://gabi.xinuos.com/elf/07-pheader.html) | Address ranges and allocations in the [core descriptors](helios/proto/runtime_core.proto) |
| Executable code | CPU instructions in the text segment | Compiled GPU kernels in CUDA modules |
| Initialized data | Constants and variables in data segments | Model weights and constants |
| Interface between program and system | System call ABI | [Graph contracts and buffer bindings](helios/model-contract.md) |
| Work the scheduler selects | Runnable threads | Requests and CUDA graphs |
| Shared cache | Page cache for file contents | [Prefix cache](docs/gpu-prefix-cache.md) for conversation state |
| Storage for inactive state | Swap space | Host RAM or disk via [prefix offload](docs/prefix-cache-offload.md) |
| Asynchronous I/O | `io_uring` | GPU kernels issue [NVMe transfer requests](helios/manifest.md#asynchronous-extent-transfers) through Helios |

Linux can run a program written in a language invented after the kernel was
released. Whether you use GCC, Clang, or a compiler you wrote yourself, the
executable must target the right CPU and follow the Linux userspace ABI.

We use Ignition with PyTorch and Triton to build model cores. A different
toolchain could package its own kernels and weight layouts in the same signed
core format. An installed copy of Hyperflare can run a model architecture
that didn't exist when it shipped, provided the core uses operations the
engine already supports.

### Loading a core

An ELF executable gives Linux an exact memory map of the program's initial
code and data segments. Each loadable segment has a file offset, a virtual
address, a size on disk, a size in memory, and access permissions. Linux can
load a position-independent executable at a different base address while
preserving the distances between segments.

A model core records an equally precise [virtual memory map](docs/runtime-core-design.md#3-address-rules)
for its buffers. A captured kernel argument can contain a literal GPU pointer.
Helios must therefore reproduce the recorded address exactly. If it cannot
reserve a required range, it stops before uploading any weights.

Helios places the weights and other data at the specified byte offsets within
the reserved ranges. It loads the compiled CUDA modules through the GPU
driver and rebuilds the CUDA graphs that invoke the kernels.

For example, if two layers never need their temporary buffers at the same
time, the model developer can give both buffers the same address. Helios
recreates that layout without knowing what either layer does.

For the KV cache, the core specifies the size of each page and the range of
page counts it supports. Helios chooses how many pages fit on the machine.
You can preview that decision with
[`flare plan`](docs/cli-design.md#serving-plans) before downloading the weights.

### Prefix caching

Two processes reading the same file can share pages in the Linux page cache.
Hyperflare's prefix cache lets two requests with the same conversation history
reuse the work of processing it.

Linux can swap out a page of database memory without knowing what a B-tree
is. The database can implement a B-tree without knowing whether the machine
has a swap file.

The same division of work applies to [prefix offload](docs/prefix-cache-offload.md).
The core declares which bytes the model needs to resume a conversation,
including its KV cache and any recurrent state. The engine can save and
restore those bytes without knowing how the model computes them. The model
code stays the same whether the engine keeps prefixes in GPU memory alone,
offloads them to host RAM, or writes them to disk.

### I/O initiated by the model

A model can also request a disk read while its GPU code is running. For
example, when a mixture-of-experts model needs to load an expert's weights
from disk, its GPU code chooses where to put them and which other expert
to evict if it needs the space.

The GPU kernel posts a 64-byte `DISK_TO_DEV` command to a queue it shares
with Helios. The signed core lists the byte ranges available for reading.
The command gives the ID of one of those ranges, a destination offset in a
GPU memory pool, a priority, and a completion slot. Helios validates the
range ID and buffer bounds, reads the data, and signals completion once the
transfer finishes.

The model developer can change how the core predicts which experts to
prefetch without changing Helios. Helios can change how it schedules disk
reads without knowing what an expert is.

### Backward compatibility

We hope to take backward compatibility for model cores as seriously as the
Linux kernel developers take the stability of the
[userspace ABI](https://docs.kernel.org/admin-guide/abi.html).
Our goal is to avoid intentional breaks in compatibility and to fix any
regressions immediately.

You can upgrade Hyperflare and benefit from improvements to scheduling and
caching without rebuilding or re-signing your cores.

## Documentation

To build a core from a checkpoint, use [Ignition](docs/model-preparation.md)
and the official model recipes in
[local-inference-lab/hyperflare-recipes](https://github.com/local-inference-lab/hyperflare-recipes).
A core built on Linux can also run [natively on Windows](docs/windows.md)
on compatible hardware.
See the [CLI guide](docs/cli-design.md) for configuration, the
[core principles](docs/core-principles.md) for the architectural boundary, and
[runtime core design](docs/runtime-core-design.md) and
[GPU prefix cache](docs/gpu-prefix-cache.md) for runtime architecture.

## Licensing and contributions

Hyperflare's project code is licensed under [Apache 2.0](LICENSE). Contributions
require the sign-off described in [CONTRIBUTING.md](CONTRIBUTING.md).
Third-party attributions are listed in [NOTICE](NOTICE); upstream terms remain
applicable to third-party code and assets.

The PyTorch-derived image resizing implementation in `helios/` retains the
[PyTorch BSD-style license](helios/licenses/PyTorch.txt), also distributed with
[Heliopause](heliopause/licenses/PyTorch.txt). The DeepSeek recipe assets in
[local-inference-lab/hyperflare-recipes](https://github.com/local-inference-lab/hyperflare-recipes)
retain their MIT license. The
`heliopause/LICENSE` and `heliopause/NOTICE` symlinks refer to the root files for
Python package distribution.

Upstream chat templates are fetched with the model checkpoints and annotated
locally using bundled insertion patches. Gemma uses pinned Google sources.
The custom Kimi segmented renderer is included as project code. Downloaded
model assets and exported model cores retain their upstream terms; see
[frontend preparation](docs/model-development.md#sampling-and-frontend-metadata).
