# Model preparation and serving

## Runtime cores

Ignition prepares a source checkpoint into a **runtime core** published under
`paths.core_cache` (default `~/.cache/flare/cores`). `model.safetensors` holds
signed `flare.manifest`, unsigned `flare.locations`, and frontend assets;
companions hardlink content-addressed weights, initial state, zstd level-3
cubins, and graph records. `ignition convert CACHE_ENTRY --output DIRECTORY`
copies directory form; `--form packed --output FILE` packs one `.safetensors`
file without a signing key or GPU. Each TP size requires its own core, cache
layouts and page precisions (FP8 E4M3 KV, BF16 draft/selector keys, packed
latents, recurrent state) are fixed at export, development exports create a
per-user key when `[publishing]` is absent, and Helios loads cores without
Python. See [core format](core-format-design.md),
[core snapshots](cli-design.md#core-snapshots), and
[signing](cli-design.md#signing-and-local-development).

## Environment setup

`pyproject.toml` exact-pins (`==`) the listed PyPI and CUDA preparation
dependencies (`torch`, `torchvision`, `transformers`, `nvidia-cutlass-dsl`,
`cuda-python`, `cuda-tile`, `safetensors`, `tokenizers`, `huggingface-hub`,
`accelerate`, `Pillow`, the Linux `nvidia-cublas` override, and the Linux and
Windows `nvidia-nvjitlink` override that fixes the `libnvJitLink` version used
for [fat-cubin linking](core-format-design.md)), tracks
`branch = "main"` of `local-inference-lab/flashinfer` in `[tool.uv.sources]`,
and provides the recipe-free `ignition-core` CLI. Official model recipes and
the `ignition` CLI live in
[`local-inference-lab/hyperflare-recipes`](https://github.com/local-inference-lab/hyperflare-recipes).
`uv.lock` is gitignored rather than committed; CI resolves FlashInfer `main`
directly while the listed PyPI and CUDA dependencies stay exact-pinned in
`pyproject.toml`.

Build the native CLI and synchronize the preparation environment from the
repository root (re-run after Rust changes in `heliopause/` or Helios code it
links):

```sh
cargo build --release --manifest-path flare-cli/Cargo.toml
python3 scripts/setup_preparation.py
```

`scripts/setup_preparation.py` defaults to `sync`
(`uv sync --extra prepare --extra test`). Available subcommands:

- `sync [--qualification]`: synchronize `.venv` from `pyproject.toml`, reusing
  any untracked local `uv.lock` for the resolved FlashInfer commit until
  `upgrade` is run (add `--qualification` to rebuild `flare-heliopause` with
  `--features=qualification`).
- `link --flashinfer ../flashinfer [--qualification] [--no-sync]`: overlay a
  sibling FlashInfer checkout in editable mode without editing `pyproject.toml`.
- `upgrade [--qualification]`: advance `flashinfer-python` to upstream `main`
  head and rebuild `flare-heliopause`.
- `status`: inspect installed `ignition`, `flare-heliopause`, and
  `flashinfer-python` origins.

Pull requests that depend on an unmerged `local-inference-lab/flashinfer` pull
request may add `Depends-On: local-inference-lab/flashinfer#NNN` on its own
line in the PR body; `python-cpu.yml` overlays that PR head for CI execution
and blocks `depends-on-gate` until it is merged into `main`.

Process-local PyTorch and Triton fixes live in `ignition.runtime_patches`
([runtime patches](preparation-development.md#runtime-patches)).

Native builds require a C/C++ compiler, CMake, Ninja, pkg-config, `protoc`,
OpenSSL headers, Python headers, and liburing headers (on Ubuntu:
`sudo apt-get install build-essential cmake ninja-build pkg-config protobuf-compiler libssl-dev python3-dev liburing-dev`).
Windows builds also need Perl for bundled static OpenSSL (resulting binaries
need no OpenSSL DLLs); JPEG decoding builds bundled libjpeg-turbo. Preparation
needs the CUDA toolkit (`nvcc`, CUPTI); export compiles the GPU KV-cache codec
(`kv_codec_gpu.cu`) with `nvcc`, caching cubins under
`[paths] kernel_cache/kv_codec` or a private mode-`0700` fallback under
`$TMPDIR`. `[paths] cuda` selects a toolkit directory; otherwise non-Windows
hosts follow `CUDA_HOME` and `/usr/local/cuda` rules in
[the CLI design](cli-design.md). The `prepare` extra installs
`cuda-tile[tileiras]`, whose `tileiras` compiler is discovered in Python
independently of the native build toolkit.

The three DeepSeek Rust crates share a pinned revision of
[`local-inference-lab/deepseek-recipe`](https://github.com/local-inference-lab/deepseek-recipe)
(`flare` branch: normalized-message byte boundaries, advisory hints, numeric
V4.1 reasoning effort) in `helios/Cargo.toml`. When updating them, integrate
upstream changes on that branch, update all three pins together, refresh all
five lockfiles (`helios/Cargo.lock`, `flare/Cargo.lock`, `flare-cli/Cargo.lock`,
`heliopause/Cargo.lock`, `flare-winui/bridge/Cargo.lock`), rebuild Flare and
Heliopause, run Helios frontend/protocol tests, and compare rendered prompts
and token IDs against upstream.

## Preparation resources

Core assembly holds file handles and cache leases for every rank's weight
payloads until publication finishes. On Unix, assembly preflights
`RLIMIT_NOFILE` against open descriptors, payload handles, and leases before
staging rank payloads; for 16-rank Linux exports, set at least
`ulimit -Sn 65536` within a permitting hard limit. Checkpoint reads use b12x's
pinned-host reader, initializing only each rank's destination GPU.

Kernel tuning checkpoints each completed measurement batch in a SQLite database
beside the kernel selection cache (saved per rank, including completed local
races awaiting winner exchange). Restarting resumes from measured candidates
and the carried winner; interruptions lose only the in-flight batch while
compiled kernels stay cached. Partial checkpoints require matching candidate
program identities, effort, tuning shard count, and measurement settings
(kernel or predicate edits invalidate affected races; completed selection
caches work across shard counts). Resource-dependent cooperative launch
rejections retry on restart; fatal CUDA errors require fresh processes.

`--compile-workers N` (overriding `[preparation] compile_workers`) budgets
per-host CPU compiler processes shared across local ranks; automatic sizing
lives in `ignition/preparation/host_memory.py` (32 GiB/complete-forward worker,
4 GiB/staged-template worker, 2 GiB single-worker floor; Linux `> 16 GiB`
integrated hosts additionally size inner Inductor `compile_threads` per outer
worker at 1 GiB/inner worker from remaining CPU and unified-memory headroom
when Inductor uses subprocess pools, while discrete GPUs, Windows hosts, and
Linux `<= 16 GiB` integrated SoCs keep `compile_threads=1`; Linux `<= 16 GiB`
integrated SoCs use a 128 MiB OS floor,
2 GiB/forward worker with 256 MiB floor, and 1 GiB/tuning worker with 128 MiB
growth reserve, bounded by cgroup-v2 limits). Recipes can scope the
integrated-GPU OS-headroom reservation within a preparation block via
`host_memory.integrated_headroom_bytes_override(nbytes)` without changing
defaults or discrete-GPU behavior. Linux `<= 16 GiB` integrated SoCs
split kernel tuning into memory-bounded jobs. `--compile-gpus LIST` (local preparation only;
indices relative to `CUDA_VISIBLE_DEVICES` when set, otherwise NVML indices)
shards `CompilePool` forward compilation across homogeneous local GPUs without
changing serving tensor parallelism: every helper GPU is validated fail-closed
against the serving GPU hardware properties (compute capability, device model,
SM count, opt-in shared memory, and memory topology), partitioned disjointly
across local ranks, and bounded by per-GPU free VRAM, shared host RAM, and
`--compile-workers`. Helper GPUs may include the serving GPUs but must stay
disjoint from non-serving `--tuning-gpus` replicas. See
[CLI flags](cli-design.md#31-ignition-command-line-flags) for
`--autotune-effort`, `--lock-gpu-clocks`, `--tuning-gpus`, `--compile-gpus`,
`--gpus`, and runtime memory or capacity flags.

### Re-exporting with cached weights

`--reuse-weights` rebuilds graphs for the same checkpoint revision, TP size,
architecture, and compatible weight layouts (including Engram file-backed
tables, quantization, vocabulary maps, and hashing parameters). It reuses the
cached default core's signed weight hashes and initializer mappings, skips
reading declared numeric weights, and hardlinks cached payloads without
rehashing while still running loading, preparation, and capture. Cached bytes
are authoritative; use ordinary export after changing weight values or packing.
`--no-weights` hashes live weights and requires exact cached payloads (mutually
exclusive with `--reuse-weights`). See
[export flags](cli-design.md#31-ignition-command-line-flags).

## Official model recipes

Official recipes, export commands, hardware profiles, and qualification notes
live in [`local-inference-lab/hyperflare-recipes`](https://github.com/local-inference-lab/hyperflare-recipes/blob/main/docs/model-preparation.md);
external recipe packages depend on `ignition` and pass their `Recipe` tuple to
`ignition.cli.main(...)`.

## Muse Glimmer 30B

The `muse-glimmer-30b-nvfp4` alias selects
[`original-el8/Muse-Glimmer-30B-NVFP4`](https://huggingface.co/original-el8/Muse-Glimmer-30B-NVFP4)
at revision `b47e1e9f77d9a86e18cda5e318c68c632a7fbe59`. The recipe is
`muse_glimmer_nvfp4`; the name states the checkpoint's uniform NVFP4 (W4A4)
design, as distinct from the mixed-precision `nvidia/Muse-Glimmer-30B-NVFP4`
recipe upstream. Preparation uses one
SM120 GPU, the checkpoint's NVFP4 text projections (q/k/v fused, the attention
gate as its own projection, mlp gate/up fused; the ModelOpt `config_groups`
metadata selects them and the `model-inputscales.safetensors` shard is read
through the checkpoint index), FP8 E4M3 KV storage, a 1,048,576-token declared context (native 131,072; no
rope scaling — the sliding layers are bounded at 2048 and the full layers carry
no positional encoding; `--max-context-tokens` serves a smaller window),
eight concurrent requests by default and up to sixteen with
`--max-concurrency 16` (a lone request may reach the full 1,048,576 tokens;
with every admitted request active each is guaranteed the pages the GPU holds ÷
concurrency × 128 tokens, reported by the export's `Allocate cache` line), and
4096-token prefill chunks. The 52 layers alternate
39 sliding-window layers (2048 tokens, rope 500000) with 13 full-context layers
without positional encoding; the sigmoid attention gate multiplies the raw
attended value, the four per-layer norms are centered RMS norms, and the head
applies `output_multiplier` then 20·tanh(x/20) softcapping. The vision tower is
prepared by default: up to four 32 MiB images per request through the
`muse_glimmer` image profile (Glimmer's `smart_resize` grid at factor 28 under
4096 merged tokens, antialiased Lanczos resampling, window-ordered patches in
32×32-patch cells, four-tap bilinear position-table interpolation), 37 window and
13 full vision layers, a 2×2 pixel shuffle, and the adapter and projection,
injected at `<|patch|>` positions between `<|image_start|>` and `<|image_end|>`.
Video parts (`<|video|>`) are rejected; `--language-model-only` prepares text alone.

DFlash drafting uses
[`z-lab/Muse-Glimmer-30B-DFlash2`](https://huggingface.co/z-lab/Muse-Glimmer-30B-DFlash2)
at revision `b54ffdd11fa9cfe2af370012e5763d492c904128`. Preparation downloads
its configuration and weights into the configured Hugging Face hub cache. The
five-layer BF16 DFlash2 draft, fine-tuned from the first-party drafter, runs
sixteen-token blocks with fifteen proposed tokens: context projected from target
layers 1, 13, 25, 37, and 49 through `fc` and `hidden_norm`, 2048-token sliding
attention, mask token 201818, two-tap grouped convolutions (kernel 2, group 16)
before each attention and MLP, a rank-256 top-16 candidate selector, and the
target's output multiplier and softcap applied to the draft head. Target and
draft histories use unit-scale FP8 E4M3 storage. The default packed catalog holds
64 speculative rounds across batches one, two, four, and eight (one through
sixteen at `--max-concurrency 16`) with up to 128 packed target rows; `--mtp-draft-tokens N` selects zero through fifteen proposals, and
`--no-mtp` skips the draft download, weights, state, and speculative graphs.

Draft weights occupy 5,544,328,424 bytes. Each continuation row occupies
62,914,560 bytes with draft history or 41,943,040 bytes with `--no-mtp`; each
128-token paged KV block occupies 851,968 bytes. The export inventory on an RTX
PRO 6000 reports 28,885.60 MiB of resident weights (text, vision tower, and
drafter) and 4,617,488,302 bytes of graph scratch, capture pool, vision arena,
owned tensors, and graph I/O, which the recipe declares as its rank-one costs.

Sampling defaults carry over from Muse Spark, since the model card recommends
none: temperature 1.0, top-p 1.0, and top-k disabled. The chat template's
`reasoning_strength`, `knowledge_cutoff`, and `current_date` keep their template
defaults and are set through `chat_template_kwargs`.

Ignition applies `ignition/recipes/muse_glimmer_nvfp4/assets/chat_template.patch.json`
to the downloaded checkpoint template; the frontend otherwise matches Muse
Spark's recipient headers, ATEM tools, and end markers.

```sh
.venv/bin/ignition export muse-glimmer-30b-nvfp4 --gpus 0 --prompt-logprobs
.venv/bin/ignition convert CACHE_ENTRY --form packed --output /data/flare-runtime/muse-glimmer-tp1.safetensors
flare/target/release/flare run /data/flare-runtime/muse-glimmer-tp1.safetensors --gpus 0
# against the console-served instance (no container of its own); --image/--package/--publisher-keys/--trust-store serve one instead
.venv/bin/python -m qualify.long_context_passkey --base-url http://127.0.0.1:8100 --output qualify/results/glimmer-passkey --model-id Muse-Glimmer-30B \
    --lengths 100000,200000,320000,520000,1000000 --tokens-per-record 56.54 \
    --template-kwargs '{"reasoning_strength": "low"}' --max-tokens 256 --timeout 1800
```

## Elephant-1

The `elephant-1-9b` alias selects
[`baselabs/elephant-1`](https://huggingface.co/baselabs/elephant-1) at revision
`b3f8a93462fb1051a9de031e94a7ff380e254072`, a Qwen3.5-9B fine-tune that answers
a question by one prefill: the prompt ends at an answer line and the option
probabilities are the next-token distribution over the option letters. The
recipe is `elephant1`. It prepares the language model only: 24 Gated DeltaNet
layers (16 key and 32 value heads) and 8 full-attention layers with a sigmoid
output gate, 64 of 256 head dimensions rotated at theta 1e7. The checkpoint's
333 `model.visual.*` tensors are skipped, and a request with an image part is
refused with `prepared model does not support image inputs`.

The checkpoint is BF16. Preparation packs the attention, MLP and Gated DeltaNet
projections to NVFP4 with BF16 activations (W4A16, group-16 block scales, one
gain per tensor from its largest magnitude) and keeps the embedding, vocabulary
head, normalization weights, Gated DeltaNet convolution and per-head scalars in
BF16. KV pages are BF16 and the recurrent state is FP32. A checkpoint that
declares its own `quantization_config` is rejected.

The recipe declares the trained 16,384-token context, 128-token pages, two
concurrent requests, a prefill chunk of the whole context and no
speculation. A prompt longer than the context is rejected, not truncated.
Sampling defaults are temperature 1.0, top-p 1.0 and top-k 1, since the model
card gives none and a decision read samples nothing.

The checkpoint's full-attention layers were trained with a block mask: a token
attends to every token of its own block and of every earlier block, where the
blocks are the shared prefix (system turn and state) and the question. The core
declares the tokens of `</state>` and the blank line after it as its block-end
marker. A prompt holding the marker once is served with that mask, each block
in one prefill submission; a prompt without it is served causally; a prompt
holding it more than once is refused with `prompt holds the block-end marker
more than once`. The Gated DeltaNet layers are causal. The end of the prefix
block is a prefix-cache checkpoint, so further questions about one state
prefill only their question. Prompt logprobs are null inside a block. An answer
longer than one token decodes causally after the question block, which the
model was not trained for. Only Helios applies the mask: `ignition debug-serve
--direct` uploads no block distances, so that diagnostic path runs every prompt
causally, without an error.

Preparation needs FlashInfer Gated DeltaNet prefill and decode operators that
accept two value heads per key head. The FlashInfer revision pinned in
`pyproject.toml` accepts only three; [docs/TODO.md](TODO.md) tracks the pin.

```sh
.venv/bin/ignition export elephant-1-9b --gpus 0 --max-concurrency 4
flare-cli/target/release/flare run CACHE_ENTRY --gpus 0 \
  --memory-limit 0.88 --kv-cache-limit concurrency
```

A caller renders the prompt with the vendor rules (OneJev `qev.prompt` and the
checkpoint's chat template with `enable_thinking` false) and reads the answer
through Completions: `max_tokens: 1`, `logprobs: 20`, and `logprob_token_ids`
naming the option letters' tokens. Normalizing the returned letter
probabilities gives the option distribution. The twenty most likely tokens are
not a sufficient readout, because the model is trained on the letters' relative
logits: on the probe set below the vendor runtime places a mean 0.61 of the
next-token probability on the letters, and the core's twenty most likely tokens
held every letter for 132 of the 157 questions with at most 20 options.

Core `gb202-tp1-202611171634` was exported on an RTX PRO 6000 Blackwell (GB202)
at concurrency 2. Served with the flags above on an RTX 5060 Ti with 16 GB,
beside about 1.7 GB of desktop use, the `flare` process held 10,428 MiB after
answering the probe set below; the causal
core with 2,048-token prefill chunks held 9,608 MiB. Core
`gb202-tp1-202611200624`, exported the same way at concurrency 4, held
11,596 MiB (12.16 GB) on that card, inside the 12.5 GB the recipe targets: its
KV cache holds four 16,384-token contexts (2.3 GiB, 65,536 tokens), and four
concurrent questions of about 9,030 tokens each returned every option letter's
logprob in 12.8 to 14.8 s, their prefills running one at a time. The probe set
below was scored on the concurrency-2 core. On that card a 16,301-token
prompt prefilled in 6.3 s from an empty prefix cache, a 12,045-token one in
4.6 s and a 4,086-token one in 1.5 s, and a second question over a cached
16,236-token prefix answered in 0.07 s
(`qualify/results/elephant1-decision-parity/prefill-latency.json`, one request
at a time). `flare inspect` was not run on this core. That card is in no Flare
hardware platform list, so this is a measurement of a GB202 core, not a
qualified platform.

`qualify/elephant1_decision_parity.py` compares decision probabilities with the
vendor runtime (OneJev `81ce62f` with the checkpoint's `serve.patch`) on 160
rendered questions: 30 states with five yes/no, choice and score questions
each, a 20-option and a 26-option choice, service logs up to 16,301 prompt
tokens, and two over-length prompts. The vendor runtime takes the two blocks
from its rendering; the core takes them from the prompt's tokens, and the two
agree on all 160 prompts. The results are in
`qualify/results/elephant1-decision-parity/`:

| Comparison | Questions | Argmax agreement | Mean abs. probability delta | Maximum | Score rank agreement |
| --- | ---: | ---: | ---: | ---: | ---: |
| BF16 checkpoint under the served mask against the vendor runtime | 159 | 1.000 | 0.000 | 0.000 | 1.000 |
| Served core against the BF16 checkpoint under the served mask | 158 | 0.956 | 0.021 | 0.298 | 0.889 |

The mask comparison passes its bounds of 0.99 argmax agreement and 0.02 mean
delta. It runs the vendor's own Transformers model with the core's block rule,
so it shows the rule places the blocks where the vendor does, not that the
prepared kernels execute them exactly. The packed core fails its 0.01 mean-delta
bound, as the causal core did (0.968 and 0.017 against a causal BF16 forward):
the core does not reproduce the vendor runtime's probabilities and is not
qualified as equivalent to it. Against the vendor runtime the served core moved
from 0.924 argmax agreement and a 0.037 mean delta, with every layer causal, to
0.956 and 0.021. No BF16 core exists to separate the NVFP4 projections from the
prepared attention in that remainder; the captured attention layer matches FP32
attention under the block mask in `tests/recipes/test_elephant1_attention.py`.

Scored in both orders on a freshly started core, the 68 questions that ran once
from an empty prefix cache and once from the cached prefix block returned
identical probabilities, as did all 158 answered questions. Each of 70 prompts
that extend a prompt just served by its most likely letter resumed at the end
of the prefix block, not inside its question block, and a prompt holding the
marker twice was refused (`prefix-cache.json`). The core refused both
over-length prompts; the vendor engine, whose own limit is 32,768 tokens per
question, answered the 17,135-token one.

`qualify/results/elephant1-mask-feasibility/masks.json` holds the ablation that
set the design: against the trained mask, a causal forward agrees on 0.906 of
argmax answers with a 0.032 mean delta, a bidirectional question block alone on
0.943 with 0.021, and a bidirectional prefix block alone on 0.931 with 0.023.

The reference side needs the vendor environment from the checkpoint's
`setup.sh` and a GPU that holds the 18.8 GB BF16 checkpoint:

```sh
python -m qualify.elephant1_decision_parity reference --checkpoint CHECKPOINT --output reference.json
python -m qualify.elephant1_decision_parity core --probes reference.json \
  --url http://127.0.0.1:8000 --output core.json
python -m qualify.elephant1_decision_parity report --reference reference.json --core core.json \
  --output qualify/results/elephant1-decision-parity
```

`core --reverse` scores the probe set in reverse order; run on a freshly started
core, its file is the `--recached` input of `report` for the prefix-cache
comparison.

## VRAM inventory

Every export prints a per-rank VRAM inventory (even without `--verbose`).
Heliopause measures device usage and core allocator mappings; Ignition
attributes retained ranges to checkpoint tensors, graph temporaries, I/O and
persistent state, communication buffers, kernel globals, and allocator slack
(counting aliases once and showing representative owners for shared storage).
Preparation-only storage is listed separately from fixed core storage; cache
figures count physically backed pages rather than virtual capacity, and mapped
host or peer mappings stay outside local VRAM totals. PyTorch allocated and
reserved totals overlap attributed storage; cubin sizes exclude resident code
and driver/graph-executable overhead, which stay in the unattributed remainder.
`RuntimeCore.memory_inventory` stores every group (console shows the top five
per category) with owning classes or closures, not allocation stack traces.

## DGX Spark

DGX Spark's GB10 is SM121 and shares physical DRAM with the CPU; prepare an
SM121 core on Spark (SM120 cores fail architecture validation). Weights, KV,
registered host buffers, resident embedding tables, compiler workers, and the OS
share DRAM, so reserve host headroom via `[memory] reserve` (for example,
`reserve = "4G"` leaves 4 GiB outside the cache budget). RAM embedding tables
load before cache sizing; disk tables default to a 1 GiB host-RAM budget
(`--embedding-table-cache-size`, `0` disables) and optionally pin scales with
`--embedding-table-resident-scales`. Within `--embedding-table-cache-size`,
`disk` storage promotes complete tables in ascending layer order into host RAM
before KV sizing and defers only the remaining disk row-cache allocation past
KV, prefix-cache offload, and async-transfer allocations so unified-memory
`cuMemAlloc` does not push an already pre-faulted row cache into Linux swap.

NVML does not report VRAM capacity on Spark. Ignition detects integrated GPUs
via CUDA and plans against Linux `MemAvailable` capped by CUDA device total
(swap is not GPU capacity; CUDA free-memory queries exclude reclaimable page
cache on GB10). Compiler budgets count both CPU and GPU allocations, and Helios
sizes caches independently after loading. VMM allocations and registered host
mappings remain distinct CUDA memory types despite sharing DRAM: never
dereference a device allocation on the CPU or replace system-scope
synchronization with volatile accesses
([NVIDIA Spark CUDA guidance](https://docs.nvidia.com/dgx/dgx-spark-porting-guide/porting/cuda.html)).
For 2–4 Spark TP export and serving over ConnectX-7 RoCEnante and Orbit, see
[multi-host serving](multi-host.md).

Serve exported cores with `flare run CORE`
([runtime core design](runtime-core-design.md), [CLI](cli-design.md#32-native-serving-flags));
`ignition debug-serve` (including `--direct`/`--eager`) is diagnostic only
([debug launch](cli-design.md#development-without-core-export), [direct execution](direct-execution.md)).
