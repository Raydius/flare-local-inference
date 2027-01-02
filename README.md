# Raydius fork: patch notes

This fork carries local patches on top of [NVIDIA/hyperflare-inference](https://github.com/NVIDIA/hyperflare-inference), the upstream repository formerly named `NVIDIA/flare-local-inference` and `NVIDIA/spark-local-inference`.
This page lists each active and retired patch, what it does, and whether upstream still needs it; [FORK.md](FORK.md) describes how the fork is maintained.

## At a glance

| Item | Value |
|---|---|
| Upstream base | `20239649f` (`v0.8.1` plus fourteen commits) |
| Recipes fork | [Raydius/hyperflare-recipes](https://github.com/Raydius/hyperflare-recipes) on upstream recipes `4e75c2446`; its lock names one commit of this repository (`68338784c` at `v0.8.1-r1`) |
| FlashInfer | upstream `local-inference-lab/flashinfer` `1ee25b642`, locked via `branch = "main"` in `pyproject.toml` and recorded by exact SHA in `uv.lock`; the fork carries no FlashInfer change |
| Release name | `v0.8.1-r1`; it names `v0.8.1` because that is the newest upstream tag (`457614a19`, fourteen commits before `20239649f`) that is an ancestor of the base ([docs/packaging-and-release.md](docs/packaging-and-release.md#release-tags)) |
| Branches | `deploy` (this branch): the patch stack plus the DFlash2, Elephant-1, and Glimmer core work above it. `main`: an unchanged mirror of upstream |
| Serving image | `ghcr.io/raydius/hyperflare-inference:<version>`, built by `.github/workflows/container.yml` on each `vX.Y.Z` or `vX.Y.Z-rN` tag ([docs/packaging-and-release.md](docs/packaging-and-release.md#publish)) |
| Prepared core | [`raydollete/Qwen3.8-Flash-Next-HyperFlare-A16-Abliterated-1M`](https://huggingface.co/raydollete/Qwen3.8-Flash-Next-HyperFlare-A16-Abliterated-1M), exported with `v0.3.2-r2`; it has not been loaded on `v0.8.1-r1` ([docs/TODO.md](docs/TODO.md)) |
| Base-move record | `base/current` and the `backup/pre-rebase-<date>-*` tags in both forks, the verdicts below, and the checks a move did not run in [docs/TODO.md](docs/TODO.md) ([FORK.md](FORK.md#moving-to-a-newer-upstream) step 12) |

## Muse Glimmer 1.5 with steering

This fork exports a Muse Glimmer 1.5 30B core (Meta's NVFP4 checkpoint or `original-el8/Muse-Glimmer-1.5-30B-NVFP4-MXFP8-QAD`) with a steering sidecar built in, so one core serves both the stock and the steered model. Steering sidecar support (`--steering-sidecar`), 1,048,576-token native context, and both QAD checkpoint layouts are upstream in recipes `4e75c2446` ([PR #689](https://github.com/local-inference-lab/hyperflare-recipes/pull/689) `2c2ef761d`, [PR #654](https://github.com/local-inference-lab/hyperflare-blackwell-recipes/pull/654) `c3e898fbc`, [PR #785](https://github.com/local-inference-lab/hyperflare-recipes/pull/785) `4b70b86e0`, and [PR #804](https://github.com/local-inference-lab/hyperflare-recipes/pull/804) `686228aa0`/`888d5eebe`); the recipes fork adds the BF16 KV cache default, `--draft-model`, and `--online-mxfp8` rebuild/manifest guards.

**Export.** With the recipes fork's `deploy` branch installed, pass the sidecar to `ignition export`:

```sh
ignition export <checkpoint-dir> \
  --draft-model <draft-dir> \
  --mtp-draft-tokens 15 \
  --max-concurrency 16 \
  --steering-sidecar <sidecar>.safetensors
```

- `<checkpoint-dir>` is a local copy of `meta-models/Muse-Glimmer-1.5-30B-NVFP4` or `original-el8/Muse-Glimmer-1.5-30B-NVFP4-MXFP8-QAD`, and `<draft-dir>` the `meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant` DFlash2 draft.
- The sidecar is a schema-v2 `post_o_proj` file. The tested one is `steering/cobalt-muse-glimmer-lda-v2.safetensors` from the `JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE` repository.
- BF16 KV cache is this fork's default (`--kv-cache-dtype fp8` remains selectable); 1,048,576-token context is upstream's default.
- The sidecar and the draft length are fixed at export; changing either needs a new export.

**Use.** Steering is off by default. Set it per request with `steering_scale`, from 0.0 (stock) to 1.0 (fully steered):

```json
{"core_parameters": {"steering_scale": 1.0}}
```

To change the default for every request, start the server with `flare run ... --core-parameter steering_scale=1.0`.

**Tested.** On 2027-01-02 on an RTX PRO 6000 (96 GB), `local/flare-ignition:0.8.1-r1` loaded the `0.8.0-r2`-exported QAD core (`gb202-tp1-202612302036`, 5.6 s startup) and exported and served its own QAD core (`gb202-tp1-202701020856`, ~38 min, 24.5 GiB model memory, 5,410,816 KV tokens). Served checks passed `/v1/models` parity, plain text (streaming and non-streaming), 3-turn chat, image input, tool calls (`auto` and `required`), strict JSON schema, 8 concurrent requests, engine DUO steering (`steering_scale` `0.0` matching stock on 3 prompts at temperature 0; `1.0` producing coherent steered output), and router `x-flare-steering` (`on`, `off`, absent, and `auto` switching only on refusals with zero `fail_open`). On the same `0.8.1-r1` image and GPU, a NemoChonk Nano 95B (`mistral5`) core (`gb202-tp1-202701021005`, `--moe-w2-compact auto`, `--autotune-effort default`) exported and passed text, image, 3-turn chat, 192K-token lookup, 26 tool-call requests (0 invalid), streaming, strict JSON schema, 8 concurrent requests, and router checks (~298 tok/s at 1 request and ~2,175 tok/s at 16 requests at 475 W). Multi-GPU export/serving, Qwen and Elephant-1 exports, and RTX 5060 Ti serving were not tested on `v0.8.1-r1`.

The full patch record is under [Active patches](#active-patches).

## How to read the patch list

- **Verdict.** Each active patch states whether it is still needed on the base: *kept*, or *adapted* when it was also fitted to a mechanism upstream added. Each retired patch says what replaced it, usually an upstream commit.
- **Judged against.** Core patches: upstream `20239649f` (`v0.8.1` plus fourteen commits). Patches marked "recipes fork": upstream recipes `4e75c2446` installed with that core.
- **Where the code is.** A patch marked "recipes fork" has its code in that repository, under `hyperflare_recipes/` and `qualify/`. Upstream moved model recipes, reusable components, reference models and qualification drivers there in `17bb3c4a`.
- **Unrun checks.** Checks that have not run on this base are listed in [docs/TODO.md](docs/TODO.md) and the recipes fork's [docs/TODO.txt](https://github.com/Raydius/hyperflare-recipes/blob/deploy/docs/TODO.txt).
- **Qwen 3.8 DFlash2.** Packages are exported through upstream's own path (`d68ed8f5`, `--speculative-method dflash2`, since 2026-11-04). The fork's `qwen38_dflash` recipe was retired on 2026-11-10.

## RTX 5060 Ti compatibility

The RTX 5060 Ti (16 GB, compute capability 12.0) has served cores exported on an RTX PRO 6000 that fit in its memory, and runs the kernel and component tests. Its PCI ID `0x2d04` is in the `gb206` list of `helios/src/core/naming.rs:103`, so neither export's core naming nor `flare run`'s hardware detection refuses the card; no export and no `flare run` download has run on it.

| Use | On the RTX 5060 Ti | Basis |
|---|---|---|
| Serve a local core exported on an RTX PRO 6000 | Worked before the move to `c0c4f798` for cores that fit in 16 GB; not yet run on `20239649f` (`v0.8.1-r1`) | Elephant-1 cores served at 11,596 MiB (concurrency 4) and 10,428 MiB (concurrency 2) |
| Export a core | Not run on this card | Export names a core by the exporting card's GPU platform, and `platform_from_pci(0x2d04_10de)` returns `gb206` (`helios/src/core/naming.rs:103`, asserted at `:408`), so the "NVML reports unsupported GPU PCI id" stop at `heliopause/src/export/capture.rs:2292-2297` cannot fire for it. Every core this fork serves was exported on an RTX PRO 6000 |
| `flare run <model>` from Hugging Face | Not run on this card | Hardware detection maps the card's PCI ID through the same list (`flare/src/hardware.rs:22,81-84`), so the "GPU <index> has unsupported PCI ID 0x2d0410de; specify --revision" refusal at `flare/src/hardware.rs:83-85` does not occur for it |
| CUDA kernel and component tests | Works | Measured on FlashInfer `d0301ec6`; not re-run on `1ee25b642`, the revision both forks pin. On `d0301ec6`, FlashInfer's tests for the kernel families `qwen38` prepares passed apart from 13 upstream defects, and the `qwen38` fused-rotation CUDA tests passed (factor-4 YaRN included) |

- **Why a core moves between the cards.** Both report compute capability 12.0, which `ignition/planning.py` accepts as SM120, so prepared kernels and compiled forwards run on either.
- **The bound it needs.** A core records the exporting card's persisting L2 cache size: 25,165,824 bytes on an RTX PRO 6000, against a 20,971,520-byte maximum here.
  Helios lowers the recorded size to the serving card's maximum on every context it configures; that bound is upstream's own code since `e12eb2a5` (#622), at `helios/src/runtime_core/mod.rs:177,190,215,1017,3586`, and the fork carries no patch of it.
- **Loaded with the bound on upstream `59adc480f`, not with the fork's build.** A `flare` built from the branch of [PR #622](https://github.com/NVIDIA/hyperflare-inference/pull/622) loaded the Elephant-1 core `gb202-tp1-202611262358` on an RTX 5060 Ti and answered a request.
  The fork's own build has loaded no core on this card, and no load has been re-run at `20239649f` (`v0.8.1-r1`) ([docs/TODO.md](docs/TODO.md)); that load exercised a context Helios creates, while the retained-primary-context and persistent-worker contexts are covered by upstream's four guard tests at `helios/src/runtime_core/mod.rs:9204-9392`.

## Active patches

- **`patch/00-fork-tooling`** — added 2026-10-20
  - What it does: [FORK.md](FORK.md) and `scripts/fork/{sync,rebase,replay_check,gate}.sh`: the patch-stack workflow for both forks; the first three act on the repository of the working directory. `replay_check.sh` names fork work a replay lost and compiles the Helios tests; `gate.sh` runs both forks' suites in the preparation image and reruns failing tests on pristine upstream (retrying full-suite pytest when isolated reruns disagree due to upstream test-order state). `sync.sh` keeps a fork tag whose name upstream uses for another commit, reports it, and still fast-forwards `main`; its drift report measures against upstream release tags and ignores the fork's `-rN` tags. Never upstreamed
  - **Still needed:** Yes, kept — `20239649f` has no `FORK.md` and no `scripts/fork/` (`git ls-tree -r --name-only 20239649f -- FORK.md scripts/fork` is empty); `NO_PUSH=1 scripts/fork/sync.sh` exits 0 in throwaway clones of both repos
- **Serving image published to GHCR** — added 2026-11-16 · Release (`.github/workflows/container.yml`)
  - What it does: On each `vX.Y.Z` or `vX.Y.Z-rN` tag on `deploy`, builds the repository's `Dockerfile` with the version stamped by `scripts/set_release_version.py`, pushes `ghcr.io/raydius/hyperflare-inference:<version>` (the tag name without its `v`) and `:sha-<commit>`, then pulls the `sha-` tag back and requires `flare --version` to report the tag and `flare run --help` to list `--generation-defaults`, `--max-context-tokens` and `--chat-template`. The container and release workflows refuse any other tag name, including numbers with leading zeros, before a version is resolved, and `scripts/set_release_version.py` refuses the same strings. A manual run on a version tag rebuilds that release; on a branch it pushes only `:sha-<commit>` at version `0.0.0`
  - **Still needed:** Yes, kept — upstream publishes no serving image (`20239649f` has no `.github/workflows/container.yml`), and `scripts/set_release_version.py` on unpatched `20239649f` rejects `-rN` revision suffixes where the fork's `RELEASE_VERSION` accepts `0.8.1-r1` and rejects leading-zero revisions. Workflow runs on `v0.8.1-r1` are tracked in [docs/TODO.md](docs/TODO.md)
- **`patch/01-generation-defaults`** — added 2026-10-21 · Serving
  - What it does: `flare run --generation-defaults <JSON>` merges sampling keys, `max_new_tokens` and `chat_template_kwargs` into the package's server config (unknown key or out-of-range value is a startup error naming it). Packages keep loading
  - **Still needed:** Yes, kept (re-verified on `20239649f`) — unpatched `20239649f` has no `generation_defaults` flag in `flare-cli/src` or `flare/src`, while the fork's `flare run --help` exposes `--generation-defaults <JSON>`
- **`patch/03-context-and-chat-template`** — added 2026-10-21 · Serving
  - What it does: `flare run --max-context-tokens <N>` lowers the per-request context (`max_sequence_tokens`); above the package's prepared context, or off its page size, is a startup error naming both. `flare run --chat-template <FILE>` replaces the package's `chat_template` asset with the file (hashed at startup); a package with no Jinja frontend is a startup error. The package file is never written
  - Interactions with upstream `#1178` (`--kv-cache-extend`) and `#1389` (template prefix-boundary marks): `NativeModel::load_agreeing` runs using `args.load_options()` before `apply_max_context_tokens` updates the server config, so on discrete GPUs `#1178`'s default `KvCacheExtend::Auto` sizes its automatic host-RAM KV-extension floor against the core's full prepared context unless `--kv-cache-extend off` is passed (threading `--max-context-tokens` into `LoadOptions` is tracked in [docs/TODO.md](docs/TODO.md)). Upstream `#1389` inspects template marks for prefix-cache boundaries; custom `--chat-template` files that omit those marks still render without boundary markers and do not fail startup.
  - **Still needed:** Yes, adapted (flags stay on `Run` only; `flare plan` rejects them) — unpatched `20239649f` has neither `max_context_tokens` nor `chat_template` in `flare-cli/src/cli.rs`, while the fork's `flare run --help` exposes `--max-context-tokens <N>` and `--chat-template <FILE>`
- **Parseable undeclared ATEM tool calls under `tool_choice: "auto"` (`076a2e0ef`, rebased `bcbfd9127`)** — added 2026-12-30, adapted 2027-01-01 · Serving (`helios/src/output/{pipeline,recipient}.rs`, `helios/src/server/{output,stops,logprobs}.rs`, `helios/src/grammar{,/strict}.rs`)
  - What it does: Preserves `OutputConfig.allow_undeclared_tools` so parseable ATEM tool calls to undeclared tools still emit structured tool calls under `tool_choice: "auto"` without bypassing `required` or named-tool grammar constraints.
  - **Still needed:** Yes, adapted (to upstream `#1589` `super::tagged::partial_marker` and `#1648` `OutputConfig.structured_allows_tools`) — unpatched `20239649f` has no `allow_undeclared_tools` and drops undeclared ATEM tool calls under `tool_choice: "auto"`.
- **Jinja `reasoning_effort: "none"` lowering, `Effort::ResponsesMedium`, and compaction guards (`ee7792f57`, `84c17905e`)** — added 2026-12-19, narrowed 2027-01-01 · Serving (`helios/src/frontend/mod.rs`, `helios/src/server/{config,request,protocol/decode}.rs`, `helios/src/runtime_core/protobuf.rs`)
  - What it does: Retains `Effort::ResponsesMedium`, `enable_thinking`-agnostic `reasoning_effort: "none"` lowering (`enable_thinking_sensitive` / `renders_enable_thinking`) without overriding declared effort vocabularies, `opts.compaction` guards on `constrain_choice` and `skip_response_format_suffix`, exhaustive `ImageLayoutKind` validation covering upstream `#1648` `SlicedCanvas`, and `pre_move_windowed_patch_contract_is_refused_at_load` alongside the legacy tag-11/12/13 refusal tests. `WindowedPatch`, `modelopt_w4a16_nvfp4_layers`, PR #1283, PR #1284, and PR #1365 are retired below.
  - **Still needed:** Yes, adapted (to upstream `#1283`, `#1284`, `#1365`, and `#1648`) — unpatched `20239649f` carries neither `Effort::ResponsesMedium` nor `enable_thinking`-agnostic `"none"` lowering.
- **Elephant-1 recipe `elephant1` (`2e8f5d58`, `c2f2d052`, `e65c6c30`, `8797f6db`)** — added 2026-11-16 · Prepared (recipes fork, `hyperflare_recipes/recipes/elephant1`, `hyperflare_recipes/components`, `hyperflare_recipes/recipes/qwen38_dense/decoder.py`)
  - What it does: Serves `baselabs/elephant-1` (alias `elephant-1-9b`, served name `Elephant-1`), a text-only Qwen3.5-9B decision model, inside 12.5 GB: preparation packs the BF16 body projections to NVFP4 W4A16 (`pack_body_nvfp4` in `hyperflare_recipes/components/weights.py`) and keeps the embedding, head, norms and Gated DeltaNet scalars in BF16; the 333 vision tensors are skipped and image inputs refused. Context 16,384 tokens, concurrency up to 4. FlashInfer `1ee25b642` (a descendant of `03328b4a` and #215) accepts Elephant-1's 2:1 value-to-key head ratio in both GDN decode and prefill.
  - **Still needed:** Yes, adapted (to upstream `#828` NVFP4 KV cache: explicit `kv_cache_dtype = "bf16"`, `gdn_key_heads`, `gdn_value_heads`, and `gdn_value_dim` on `elephant1/config.py`, and strict `kv_cache_dtype == "fp8"` query-dtype selection in `qwen38_dense/decoder.py`) — upstream recipes `4e75c2446` has no `elephant1` recipe or `elephant-1-9b` alias. CPU recipe tests pass in the move gate at `20239649f` / `4e75c2446`. No core has been exported on `v0.8.1-r1` ([docs/TODO.md](docs/TODO.md))
- **Elephant-1 trained block mask (`5acb610d`, `6d67fd70`)** — added 2026-11-17 · Serving (`helios/`) and Prepared (recipes fork, `hyperflare_recipes/recipes/elephant1`)
  - What it does: A prepared contract may declare a block-end marker (`FrontendContract.block_end_marker`, field 100). Helios splits a prompt holding the marker once into two atomic prefill spans, serves a prompt without it causally, and refuses one holding it more than once; spans travel in `RequestSpec::atomic_spans`, no prefix-cache key exists inside a span, and the end of the first block becomes a checkpoint boundary. A preempted request keeps its generated tokens in the last block.
  - Field number and re-export requirement: upstream `#1140` claimed `FrontendContract` field 11 (`speech`), `#1336` claimed field 12 (`reasoning_effort`), `#1525` claimed field 13 (`encode`), and `#1318` claimed field 14 (`transcription`). `block_end_marker` stays on field 100 (`helios/proto/runtime_core.proto`). **Elephant-1 packages exported before `v0.8.0-r1` (recording `block_end_marker` on field 11, field 12, or field 13) are refused at load (`pre_move_tag_11_elephant1_contract_is_refused_at_load`, `pre_move_tag_12_elephant1_contract_is_refused_at_load`, and `pre_move_tag_13_elephant1_contract_is_refused_at_load` in `helios/src/runtime_core/protobuf.rs`) and need a new export on `v0.8.0-r1` or later.**
  - **Still needed:** Yes, adapted (to upstream `#1318` `transcription = 14`, and `!self.has_audio_output()` on the speech-frontend validation guard in `helios/src/model/contract.rs`) — upstream `20239649f` has no `block_end_marker` in `helios/proto` or `helios/src` and no `RequestSpec::atomic_spans` field.
- **`ignition export --recipe` / `--draft-model` (`2c8ba959`)** — added 2026-11-02, adapted 2026-11-28, extended 2026-12-22 · Prepared (`ignition/cli`; the `--draft-model` group in the recipes fork, `hyperflare_recipes/parameters.py`)
  - What it does: `--recipe` names the recipe that prepares a local checkpoint directory; `--draft-model` supplies a local draft folder for `qwen38` and `muse_glimmer`. A core's rebuild record carries both (`draft_model.folder` by folder name, never host path).
  - **Still needed:** Yes, adapted (passes `extra_commands=extra_commands` on dynamic re-parse in `ignition/cli/__init__.py` while keeping `--recipe` excluded from `rebuild`) — unpatched `20239649f` / `4e75c2446` carries neither `--recipe` nor `--draft-model` (`DraftModelParameters` absent from `4e75c2446`).
- **BF16 KV cache default, `--draft-model`, and `--online-mxfp8` rebuild/manifest guards for `muse_glimmer`** — added 2026-12-22, narrowed 2027-01-01 · Prepared (recipes fork, `hyperflare_recipes/recipes/muse_glimmer/recipe.py`)
  - What it does: Defaults `kv_cache_dtype` to `"bf16"` (keeping `--kv-cache-dtype fp8` selectable), wires `DraftModelParameters` (`--draft-model`) so `ignition export` loads the local `Muse-Glimmer-1.5-30B-NVFP4-assistant` folder offline, preserves the `--online-mxfp8` rebuild exemption for non-`MuseGlimmerCheckpoint` records lacking `bf16_lm_head`, and omits disabled `online_mxfp8*` keys for `--reuse-weights` manifest invariance. Upstream recipes `4e75c2446` merged both QAD checkpoint layouts (`#785` `4b70b86e0`, `#804` `686228aa0`/`888d5eebe`), which are retired below. Qualified on RTX PRO 6000 (SM120, 96 GB) on `v0.8.1-r1` (`gb202-tp1-202701020856`, ~38 min, all served and DUO engine/router checks passed).
  - **Still needed:** Yes, adapted — upstream `4e75c2446` still defaults `kv_cache_dtype="fp8"` for 32 GiB GPUs, declares no `DraftModelParameters`, and lacks the `--online-mxfp8` rebuild/manifest guards.
- **`--draft-model` for `qwen38` DFlash2 proposals** — added 2026-11-10 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38`; the plan field and the rebuild record in `ignition/`)
  - What it does: `ignition export --recipe qwen38` with speculative method `dflash2` loads the DFlash2 draft from the `--draft-model` folder (`config.json`, `model.safetensors`) and downloads the pinned `incoai/Qwen3.8-Flash-Next-DFlash2` snapshot only without the flag.
  - **Still needed:** Yes, kept — unpatched recipes `4e75c2446` has no `DraftModelParameters` and no `--draft-model` flag anywhere in `hyperflare_recipes/`.
- **YaRN-scaled `qwen38` contexts with DFlash2 (`> 262,144` up to `1,048,576`)** — added 2026-12-09 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38/{recipe,bootstrap}.py`, `docs/models/qwen38.md`)
  - What it does: Allows `qwen38` checkpoints declaring YaRN scaling (`text_config.rope_parameters`) up to `1,048,576` tokens to pair with `--speculative-method dflash2` using the `262,144`-token `incoai/Qwen3.8-Flash-Next-DFlash2` draft while keeping `DFlash2Config.validate_context` intact for other recipes.
  - **Still needed:** Yes, kept — unpatched recipes `4e75c2446` still calls `draft_config.validate_context(config.context)` in `hyperflare_recipes/recipes/qwen38/bootstrap.py`, whereas the fork removes that check for `qwen38` while keeping `DFlash2Config.validate_context` intact. Upstream submission remains open as [hyperflare-recipes PR #301](https://github.com/local-inference-lab/hyperflare-recipes/pull/301)
- **Elephant-1 qualification tools** — added 2026-11-16 · Tooling (recipes fork, `qualify/`)
  - What it does: `elephant1_decision_parity.py` and `elephant1_block_attention_probe.py` with results in `qualify/results/elephant1-decision-parity/` and `qualify/results/elephant1-mask-feasibility/`
  - **Still needed:** Yes, kept — fork measurement tooling (`4e75c2446` carries no `qualify/elephant1_*`), not upstreamed; not run on GPU on `v0.8.1-r1`
- **DFlash2 qualification tools (`bee64b00`, `25640c8d`, `a75e845d`, `9f764425`, `d3919444`, `d77a2055`, `4f434bdb`)** — added 2026-10-28 · Tooling (recipes fork, `qualify/`)
  - What it does: `dflash2_acceptance.py`, `dflash2_served.py`, `dflash2_draft_sweep.py`, `dflash2_long_context.py`, `dflash2_console_probe.py`, `dflash2_console_rate.py`, `long_context_passkey.py` and their results under `qualify/results/`
  - **Still needed:** Yes, kept — fork measurement tooling (`4e75c2446` carries no `qualify/dflash2_*` or `long_context_passkey.py`), not upstreamed; not run on `v0.8.1-r1`

## Retired patches

- **`WindowedPatch` image profile and `Windowed` image layout (`770757608`, wire tags `13`/`12`/`13`)** — added 2026-11-06, retired 2027-01-01 · Serving (`helios/`, `ignition/preparation/frontend.py`, `heliopause/`)
  - What it did: Carried `WINDOWED_PATCH_IMAGE_PREPARATION = 13`, `WINDOWED_IMAGE_LAYOUT = 12`, and `ImageSettings.windowed_patch = 13` so legacy fork `muse_glimmer_1_5_nvfp4` cores exported before `v0.7.8-r1` kept loading.
  - **Why retired:** Dropped by operator decision during the rebase onto `20239649f` so upstream `#1648` (`3640c2afa`, `SlicedCanvas`) keeps wire numbers `13`/`12`/`13` without renumbering. Pre-move `WindowedPatch` contracts are explicitly refused at load (`pre_move_windowed_patch_contract_is_refused_at_load` in `helios/src/runtime_core/protobuf.rs`).
- **`modelopt_w4a16_nvfp4_layers` helper (`ignition/preparation/quantization.py`)** — added 2026-12-19, retired 2027-01-01 · Prepared (`ignition/preparation/quantization.py`, `tests/preparation/test_quantization.py`)
  - What it did: Detected ModelOpt `MIXED_PRECISION` NVFP4 W4A16 layer sets for the retired fork `muse_glimmer_1_5_nvfp4` recipe.
  - **Why retired:** Dropped by operator decision during the rebase onto `20239649f`; unused after `muse_glimmer_1_5_nvfp4` retired on 2026-12-21 in favor of upstream `muse_glimmer`.
- **OpenAI `response_format` JSON-schema forwarding on Jinja templates ([PR #1283](https://github.com/NVIDIA/hyperflare-inference/pull/1283))** — added 2026-12-19, retired 2027-01-01 · Serving (`helios/src/frontend/mod.rs`, `helios/src/server/request.rs`)
  - What it did: Probed Jinja templates for `response_format` JSON-schema rendering and forwarded `response_format` when supported.
  - **Why retired:** Merged upstream in core `656f1641e` (`#1283`), an ancestor of `20239649f`. The fork keeps only `Effort::ResponsesMedium` and `enable_thinking`-agnostic `reasoning_effort: "none"` lowering.
- **Span-preserving Jinja `| replace(...)` filter and method ([PR #1284](https://github.com/NVIDIA/hyperflare-inference/pull/1284))** — added 2026-12-19, retired 2027-01-01 · Serving (`helios/src/frontend/jinja/vm.rs`)
  - What it did: Preserved ordinary token spans across Jinja `replace` calls instead of collapsing them.
  - **Why retired:** Merged upstream in core `b0183fb42` (`#1284`), an ancestor of `20239649f`.
- **ATEM forced `tool_choice` grammar constraints ([PR #1365](https://github.com/NVIDIA/hyperflare-inference/pull/1365), fork backport `dfa7e25d0`)** — added 2026-12-24, retired 2027-01-01 · Serving (`helios/src/grammar/`)
  - What it did: Constrained forced `tool_choice` (`required` and named tool) during ATEM generation.
  - **Why retired:** Merged upstream in core `fc9cfc105` (`#1365`), an ancestor of `20239649f`; fork backport `dfa7e25d0` was dropped during replay.
- **MXFP8/BF16 `muse_glimmer` QAD checkpoints, calibrated FP8 KV scales, and `--online-mxfp8` ([hyperflare-recipes PR #785](https://github.com/local-inference-lab/hyperflare-recipes/pull/785), fork backport `caba3c3ad`)** — added 2026-12-28, retired 2027-01-01 · Prepared (recipes fork, `hyperflare_recipes/recipes/muse_glimmer/`)
  - What it did: Backported upstream recipes PR #785 onto `v0.8.0-r1` so `muse_glimmer` prepared BF16-embedding/head QAD checkpoints with MXFP8 attention, calibrated FP8 KV scales, and `--online-mxfp8`.
  - **Why retired:** Merged upstream in recipes `4b70b86e0` (`#785`), an ancestor of `4e75c2446`; fork backport `caba3c3ad` was dropped during replay.
- **NVFP4 embeddings and per-tensor FP8 `lm_head` for `muse_glimmer` ([hyperflare-recipes PR #804](https://github.com/local-inference-lab/hyperflare-recipes/pull/804), fork commit `bf7ead229`)** — added 2026-12-28, retired 2027-01-01 · Prepared (recipes fork, `hyperflare_recipes/recipes/muse_glimmer/`)
  - What it did: Added single-GPU support for `original-el8/Muse-Glimmer-1.5-30B-NVFP4-MXFP8-QAD` revision `b65c2b737` (NVFP4 embeddings with a per-tensor FP8 output head).
  - **Why retired:** Superseded by upstream recipes `686228aa0` and `888d5eebe` (`#804`, supporting both TP=1 and TP=2), ancestors of `4e75c2446`; fork commit `bf7ead229` was dropped during replay while retaining the `--online-mxfp8` rebuild exemption and `--reuse-weights` manifest invariance.

- **Schema-v2 runtime steering sidecar (`--steering-sidecar`) for `muse_glimmer` ([hyperflare-recipes PR #689](https://github.com/local-inference-lab/hyperflare-recipes/pull/689), `2c2ef761df2530d0c4410e8523d28cf5924d3c30`)** — added 2026-12-26, retired 2026-12-28 · Prepared (recipes fork, `hyperflare_recipes/recipes/muse_glimmer/`)
  - What it did: Backported upstream `hyperflare-recipes` PR #689 onto the `v0.7.10-r1` recipes base so `muse_glimmer` accepted `--steering-sidecar PATH` for Flare Schema-v2 `post_o_proj` sidecars using `hyperflare_recipes/components/steering.py` and `ModelContract.core_parameters` (`steering_scale` in `[0.0, 1.0]`, default `0.0`).
  - **Why retired:** Merged upstream in recipes `2c2ef761d` (merge `1558ad680`), an ancestor of `2bbdfb347`. Fork backport commit `44368e548` was dropped during the rebase onto `2bbdfb347`.
- **1M native context default for `muse_glimmer` ([hyperflare-recipes PR #654](https://github.com/local-inference-lab/hyperflare-blackwell-recipes/pull/654))** — added 2026-12-22, retired 2026-12-28 · Prepared (recipes fork, `hyperflare_recipes/recipes/muse_glimmer/recipe.py`)
  - What it did: Raised `RECIPE.context` from `262,144` to `1,048,576` in `hyperflare_recipes/recipes/muse_glimmer/recipe.py`.
  - **Why retired:** Merged upstream in recipes `c3e898fbc`, an ancestor of `2bbdfb347`. The fork retains only its `bf16` KV cache default and `DraftModelParameters` (`--draft-model`) on `muse_glimmer`.
- **Muse Glimmer 1.5 recipe `muse_glimmer_1_5_nvfp4` (and `muse_glimmer_nvfp4`)** — added 2026-11-06, upgraded 2026-12-19, retired 2026-12-21 · Prepared (recipes fork)
  - What it did: Served `meta-models/Muse-Glimmer-1.5-30B-NVFP4` (alias `muse-glimmer-1.5-30b-nvfp4`) on one SM120 GPU with ModelOpt `MIXED_PRECISION` weights, configurable global (`fp8`/`nvfp4`/`bf16`) and sliding (`bf16`/`fp8`) KV caches, 1M context, `WindowedPatch` vision, and bare-`lm_head` W4A16 DFlash2 drafting with `--draft-model` support.
  - **Why retired:** Dropped by operator decision during the move to upstream recipes `92d9f7f3f`, superseded by upstream `6c3acae02` (#588), which adds the official `muse_glimmer` recipe for `meta-models/Muse-Glimmer-1.5-30B-NVFP4` (`muse-glimmer-1.5-30b-nvfp4`) using stock Helios `PATCH_MERGE_IMAGE_PREPARATION` and `BRACKETED_IMAGE_LAYOUT` (TP1/TP2, MXFP8/W4A16 vision, W4A16 DFlash2). Core `WindowedPatch` load support stays active so previously exported fork Glimmer 1.5 cores keep loading, alongside open core PRs #1283 and #1284.
- **`QuantizedProjection` bias numeric metadata and W4A16 `PreparedPromptScoring` `a16` binding ([hyperflare-recipes PR #576](https://github.com/local-inference-lab/hyperflare-recipes/pull/576))** — added 2026-12-19, retired 2026-12-21 · Prepared (recipes fork, `hyperflare_recipes/components/{linear,prompt_logprobs}.py`)
  - What it did: Recorded `self.bias` in `NumericStorage` inside `QuantizedProjection.__init__` and bound uncalibrated `W4A16_NVFP4` vocabulary heads to `activation_mode="a16"` in `PreparedPromptScoring.__init__`.
  - **Why retired:** Merged upstream in recipes `03145ef96` (#576), an ancestor of `92d9f7f3f`.
- **Resident Engram embedding host budget for `--kv-cache-extend` ([PR #1207](https://github.com/NVIDIA/hyperflare-inference/pull/1207), `da327d65b`)** — added 2026-12-17, retired 2026-12-21 · Serving (`helios/src/runtime_core/memory.rs`)
  - What it did: Counted resident Engram host embedding tables once when sizing `--kv-cache-extend` host RAM (`post_embedding_host_budget_from`) instead of subtracting already-allocated resident tables from post-embedding `MemAvailable` a second time.
  - **Why retired:** Merged upstream in core `ef8ced98c` (#1207), an ancestor of `706fdae0f`. Fork commit `da327d65b` was dropped during replay and `helios/src/runtime_core/memory.rs` matches upstream `706fdae0f` byte-for-byte.

- **Persisting L2 cache limit bounded by the serving device (`0d71e8920`, `2df3a6a02`)** — added 2026-11-16, retired 2026-12-09 · Serving (`helios/`)
  - What it did: A core records the exporting card's persisting L2 cache size; Helios lowered it to the serving card's maximum on every context it configured: a context it creates, a retained primary context, and the worker and compute contexts of a persistent-worker partition; the dispatch ring (#556) configures no context of its own, so the bound covered it. A core exported on an RTX PRO 6000 (25,165,824 bytes) loaded on an RTX 5060 Ti (20,971,520) before the move to `c0c4f798`. On upstream `59adc480f` with this patch (the branch of [PR #622](https://github.com/NVIDIA/hyperflare-inference/pull/622)), the Elephant-1 core `gb202-tp1-202611262358` loaded and answered a request on an RTX 5060 Ti through a context Helios creates, where unpatched `59adc480f` stops at `cuCtxSetLimit`.
  - **Why retired:** Dropped during the move to upstream `86018cf1`, superseded by upstream `e12eb2a5` (#622), whose version is a superset: `persisting_l2_limit` and `apply_driver_context_limits` at `helios/src/runtime_core/mod.rs:177,215`, called for the created contexts at `:1050` with `Some(stack_limit::STACK_LIMIT_ID)` and through `apply_context_settings` at `:3658` with `None` — the `skip_limit` argument that preserves the deferred `CU_LIMIT_STACK_SIZE` sizing the fork's helper lacked. Both fork commits were dropped in the replay with their duplicate test module, `helios/src/runtime_core/mod.rs` on the stack is upstream's blob `cf761585`, and the bound is covered by upstream's four guard tests at `helios/src/runtime_core/mod.rs:9204-9392`. No load on a smaller card has been re-run at `e6ec8ebc0` ([docs/TODO.md](docs/TODO.md))
- **Steering sidecar for Qwen3.8 (`fe18f3dc`)** — added 2026-11-30, retired 2026-12-09 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38`, `hyperflare_recipes/components/steering.py`)
  - What it did: `ignition export --steering-sidecar PATH` for `qwen38` validated a rank-2 steering sidecar, stored its constants in the core's initial state, and projected them onto the decoder's attention outputs in proportion to the per-request core parameter `steering_scale` (0.0 leaves the stock weights, 1.0 applies the steering), bound into every text-forward graph through `ModelContract.core_parameters`. An export without the flag was unchanged. Upstream's `qwen4_35b` recipe composes `qwen38`'s parameters and so also accepted the flag. Upstream's row-shard DMA prefill path applied no steering, so the decoder refused the two together.
  - **Why retired:** Dropped during the move to upstream recipes `8ce927aa`, superseded by upstream recipes `458ff567` (#108), which adds `hyperflare_recipes/components/steering.py` (277 lines), `hyperflare_recipes/recipes/qwen38/steering.py` (94), the `--steering-sidecar` flag (`hyperflare_recipes/recipes/qwen38/recipe.py:144`) and `tests/recipes/test_steering_sidecar.py` (1696 lines, 19 tests) — for `qwen38` and `deepseek41`, including the row-sharded DMA prefill paths the fork's decoder refused (`test_qwen38_decoder_run_row_shard_dma_applies_steering_across_all_branches`, `test_deepseek41_row_shard_dma_roce_and_ffn_gathered_steering`). Those three files are upstream's blobs on the stack (`1ea59b53`, `27dc61d6`, `87203da1`), so the fork keeps no steering code and no steering test: the two fork cases retired with the file are covered by upstream's `test_paged_batch_and_decoder_suffix_padding_and_live_scales` and `test_deepseek41_and_qwen38_contracts_bind_text_forwards_and_exclude_maintenance`, and the case at `tests/recipes/test_steering_sidecar.py:447`, `test_qwen38_sidecar_validation_nonzero_basis_and_rank2_projection`, is upstream's own. No steered core has been exported or served
- **DSpark drafting and DaisyRose-27B in the dense Qwen recipe (`4d91893d`, `c0cd13b4`)** — added 2026-11-19, retired 2026-12-06 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38_dense`, `hyperflare_recipes/components`)
  - What it did: Prepared the block draft `RadixArk/Qwen3.8-27B-DSpark` (`--speculative-method dspark`, 0 to 7 draft tokens, rank-256 Markov bias, FP8 paged draft history) and declared `RadixArk/DaisyRose-27B-NVFP4` as `daisyrose-27b` in `qwen38_dense`, loading through `projector="dspark"` in `dflash2_weights.py` and paged context hooks in `dflash2.py`
  - **Why retired:** Dropped by operator decision to simplify the fork because Qwen3.8-27B dense checkpoint optimizations are no longer pursued. `qwen38_dense` (`bootstrap.py`, `config.py`, `contract.py`, `pool.py`, `recipe.py`, `weights.py`) and shared components (`rotary.py`, `dflash2_weights.py`, `dflash2.py`) equal the upstream `8ce927aa` blobs; `qwen38_dense/decoder.py` retains only the three hooks required by `elephant1`. Previously exported DaisyRose and dense-DSpark cores keep loading in Helios
- **YaRN context for the dense Qwen recipe** — added 2026-11-19, retired 2026-12-06 · Prepared (recipes fork, `hyperflare_recipes/recipes/qwen38_dense`)
  - What it did: Allowed `qwen38_dense` checkpoint directories with `text_config.rope_parameters` declaring YaRN to serve extended contexts up to 1,048,576 tokens using Transformers YaRN rotary tables with the attention factor applied
  - **Why retired:** Dropped by operator decision alongside dense Qwen DSpark support to simplify the fork; upstream `qwen38_dense` serves its native 262,144-token context while config-driven YaRN remains available upstream for `qwen38` (MoE). Previously exported dense YaRN cores keep loading in Helios
- **GDN recovery binds b12x's short-conv kernel getter** — added 2026-12-01, retired 2026-12-05 · Prepared (recipes fork, `hyperflare_recipes/components/gdn_recovery.py`)
  - What it did: Invoked `b12x.sequence.short_conv.speculative_decode_short_conv_kernel()` so Triton's `warmup_triton` received a `JITFunction` instead of the getter function during wide DFlash2 GDN verification graph construction
  - **Why retired:** Upstream recipes `02bcf1aa` (#132, an ancestor of the base `e9c79ae37`) binds the kernel in `hyperflare_recipes/components/gdn_recovery.py` whether b12x exports a `JITFunction` or a getter function, and that file equals upstream's `8ce927aa` blob on the stack
- **FlashInfer `flashinfer-gdn-head-ratio.patch` (Ignition image recipe, `vllm-env/build/flare-ignition/`)** — added 2026-11-16, retired 2026-12-05 · Prepared (image)
  - What it did: Let the b12x Gated DeltaNet prefill and decode operators accept two value heads per key head as well as three, which Elephant-1 (16 key heads, 32 value heads) needs. `build.sh` applied it to every image it built
  - **Why retired:** FlashInfer `52c07864`, the revision both forks pin, contains upstream #215 (`adb09a827`): both operators accept two or three value heads per key head. The patch no longer applies to that revision; it was removed from the image recipe in `vllm-env` `2bfb44a`
- **FlashInfer pin `Raydius/flashinfer@15153084`** — added 2026-10-29, retired 2026-12-05 · Prepared (`pyproject.toml`; `pyproject.toml` and `uv.lock` in the recipes fork)
  - What it did: Installed `local-inference-lab/flashinfer@e34540cc` plus one fork commit: a compiler worker rejects a job whose result is an unresolved planning stub, and `compile_compress` memoizes through the program cache so its kernels are evicted with the rest
  - **Why retired:** upstream FlashInfer #199 (`886a1a91`) carries the same `compile_pool.py` and MLA compress changes, and the fork's two cases (`test_run_job_rejects_unresolved_planning_stub`, `test_compile_compress_memo_is_a_program_cache`) pass on unmodified `3c5c7b14`, an ancestor of the locked `5a4d39ed`. Both forks pin `local-inference-lab/flashinfer@52c07864`
- **History drafts on the parallel-draft round (`95752d66`, `83e8c54f2`, `402b416f`)** — added 2026-10-28, retired 2026-11-30 · Prepared (recipes fork, `hyperflare_recipes/components`) and Serving (`helios/`)
  - What it did: `flare run --history-drafts` copied decoded-history tokens into parallel-draft (DFlash2) rounds through the copy mask, as it already did for MTP, and Helios offered at most the lane's verifiable token count. A/B at fixed-7 on a Qwen3.8 DFlash2 package of the retired `qwen38_dflash` recipe (2026-11-06, `qualify/results/dflash2-history-drafts/`, `2e91f176`): off 497.7 / 346.4 tok/s, on 380.7 / 341.6 tok/s (c1 / c8 `code_edit` medians; 52 % of copies accepted)
  - **Why retired:** Upstream `c146d7be6` (#620) removed the copy substitution and the history-draft runtime from Helios and Ignition — `ServerConfig::history_drafts`, `Scheduler::history_proposal`, `helios/src/scheduler/decoded_history.rs` and the `--history-drafts` flag — and export now rejects a core carrying the field (`heliopause/src/export/binding.rs`) while legacy cores keep loading. Upstream recipes removed its side in `1bd120f8` (#94). At the new base `history_proposal` and `copy_bits` appear in no file and the built `flare` binary lists no `--history-drafts`. The MiMo V2.6 Pro and Nemotron 3.5 Bolt copy buffers and the Qwen3.8 DFlash2 history gain return only with the restore in [docs/TODO.md](docs/TODO.md)
- **Copy-depth acceptance attribution (`6657f7e5`, `6f25f494d`, `316a51f91`, `043448f57`)** — added 2026-11-04, retired 2026-11-30 · Serving (`helios/`)
  - What it did: The scheduler routed each accepted depth of a round to the copy curve when its copy bit was set, and left that depth out of the host-wide acceptance population that seeds the MTP curve of later requests, so copies inflated neither the packed-round allocator's curve nor later requests' starting estimates
  - **Why retired:** the same upstream `c146d7be6` deleted the copy curve and the mask argument of `AcceptanceProfile::observe`, and #644 and #645 then rewrote `policy.rs`, `rounds.rs`, `utility.rs` and `cost.rs` around that deletion. `helios/src/scheduler/speculation.rs` now matches upstream exactly and the tree carries no reference to `speculation::copied` or `COPY_DRAFT_CAPACITY`; the DFlash2 acceptance path for the served recipes comes from b12x's `VerifyKernels.verify()` offset, which replaced the hand-rolled copy path when `patch/08` retired. `RequestSpec::atomic_spans` is a separate field and stays
- **`patch/07-rope-parameters`** — added 2026-10-22, retired 2026-11-28 · Prepared (`ignition/cli`)
  - What it did: `ignition export` / `ignition debug-serve` `--rope-parameters <JSON>` applied `patch/06`'s scaling to any resolved checkpoint as a Hugging Face / vLLM YaRN `rope_parameters` object, and a core's rebuild record carried the flag. A Flash Next core exported with factor 4 over 262,144 tokens served a 1,048,576-token context (recipes fork `qualify/results/yarn-config/fork-serving-passkey.json`)
  - **Why retired:** Upstream `d3d0e783` and recipes `8ba8b287` (PR #212, hyperflare-recipes#68) take YaRN from the checkpoint's own `text_config.rope_parameters`, so a checkpoint directory whose `config.json` carries the model card's YaRN block replaces the flag; on `9375d679` the flag is an unrecognized argument. The served profile moved to such a directory: on this base it serves 1,048,576 tokens and retrieves a five-digit passkey in 6 of 6 cells at 200,000 and 1,000,000 tokens (recipes fork `qualify/results/v0.4.1-r1/qwen-passkey/`). Cores exported with the flag keep loading
- **`patch/06-qwen38-yarn-declaration`** — added 2026-10-21, retired 2026-11-28 · Prepared (`ignition/`; the alias and rotary tables in the recipes fork)
  - What it did: Johannes Bertens's `ec0a64f2`, cherry-picked: a `RopeScaling` declaration, YaRN interpolation of the Qwen3.8 rotary tables, the `qwen3.8-flash-yarn4` alias (1,048,576 tokens), and plan, identity and limits derived from the declared context. The recipes fork's `87c08409` multiplied the scaled tables by YaRN's attention factor, `0.1 ln(factor) + 1`
  - **Why retired:** Upstream `d3d0e783` derives the checkpoint context from its configuration and records it in the plan report, and recipes `8ba8b287` builds the `qwen38` tables from the Transformers YaRN initializer with the attention factor applied once. The fork's commits, `87c08409` and the alias are not carried; upstream's alias rule rejects a second alias for the same weights. A Qwen3.8 Flash Next core exported on this base from a YaRN checkpoint directory serves a 1,048,576-token context, its served checks pass, and the `qwen38` fused-rotation CUDA test with a factor-4 case passes on an RTX 5060 Ti
- **Image input for the dense Qwen recipe (`1f486f63`, `751eeefc`)** — added 2026-11-19, retired 2026-11-25
  - What it did: `qwen38_dense` prepared the checkpoint's vision encoder with the Flash Next recipe's encoder (widened for the dense model's width), gave the decoder three-axis rotary positions with a stored per-request position offset, and accepted up to four images of at most 32 MiB per request; `--language-model-only` prepared no encoder
  - **Why retired:** Upstream `0d45b17a` (#386; `32009ad1` in the recipes repository) adds image input for Qwen3.8 27B to its dense recipe: `qwen38_dense` declares `max_images=4` on upstream recipes `07d7bb3`. The fork's two commits are not carried
- **FP8 paged prefill kernel call passes `kv_tile_ranges` (`c44217ca`)** — added 2026-11-19, retired 2026-11-25
  - What it did: Passed `None` for the last launch parameter of FlashInfer's SM120 FP8 paged prefill kernel, which attends each request's whole history, as FlashInfer's own wrapper does. Without it the first execution raised `TypeError: Expects 16 parameters`, so every dense Qwen export failed after compiling its forwards
  - **Why retired:** Upstream `db4ba3d3` (`ce095402` in the recipes repository) passes the trailing argument as `None` on the gated and ungated call in `hyperflare_recipes/components/paged_tma.py` and adds a test for paged TMA prefill. The fork's commit is not carried; the test's CUDA cases have not run on this base
- **Qwen preparation accepts the locked Transformers release (`c32bb51b`)** — added 2026-11-15, retired 2026-11-25
  - What it did: `qwen38`'s model-tree and MTP-module construction accepted the `transformers==5.23.0` distribution that the lock names, as well as a Git install of revision `1d9654e7`, which was the only accepted source before
  - **Why retired:** Upstream `173eb256` (#456; `069f7189` in the recipes repository) requires the locked release: `hyperflare_recipes/recipes/qwen38/checkpoint_schema.py` declares `TRANSFORMERS_VERSION = "5.23.0"`. The fork's commit is not carried
- **Mixed speculative export fixes (`ecb6c1dc`, `388d3d21`)** — added 2026-10-31, retired 2026-11-19
  - What it did: Built the packed mixed decoder with verification off and `sampler=False`, because verification mode aliased the sample rows to the hidden rows and rejected the mixed round's scratch, and emitted the proposal depth of mixed rounds with speculation
  - **Why retired:** Upstream closed [PR #211](https://github.com/NVIDIA/hyperflare-inference/pull/211) on 2026-11-18 as superseded: `d68ed8f5` aliases the sample rows only when their shape equals the hidden rows' (never in a mixed round, so verification mode builds no sampler and aliases nothing, which is what `sampler=False` did), and `4a24d78a` derives the draft depth of speculative mixed graphs. The depth hunk had already folded into upstream's code; the decoder flag, the mixed-round call and the depth assertions in `tests/preparation/test_execution.py` now match `ba42481a`. On the retiring commit the Qwen mixed, execution, bootstrap, speculative-state, DFlash2 and parallel-draft CPU suites pass, and on GPU 1 `tests/recipes/test_qwen38_mixed_cuda.py` passes 24 of 24. Packages exported with the patch keep loading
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
