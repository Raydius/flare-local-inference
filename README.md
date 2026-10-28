# Raydius fork: patch notes

This fork carries local patches on top of
[NVIDIA/flare-local-inference](https://github.com/NVIDIA/flare-local-inference).
`deploy` (this branch) is the full patch stack; `main` mirrors upstream unchanged.
Stack base: upstream `585159c9` (2026-11-04).
History: 2026-11-04: Rebased onto `585159c9` (60 commits: ABI 6 package-defined completion capacity, sixteen-token completions, DFlash2 compact prefill + window staging, QAD draft quantization, warmup mapping reuse #154, Selene host tier, FlashInfer pinned to `560fef16`); one conflict (`flare/src/main.rs`) kept both sides; no patch retired. 2026-11-02: Rebased onto `6fa01a49` (61 commits: Muse Spark, Qwen3.8-27B DFlash2 through shared `components/dflash2.py`, vocabulary-parallel sampling #135, collective ladder, FlashInfer floated to `@main`); two conflicts (`planning.py`, `test_models.py`) kept both sides; no patch retired.
Maintenance workflow: [FORK.md](FORK.md).

## Active patches

| Patch | Added | Layer | What it does |
| --- | --- | --- | --- |
| `patch/00-fork-tooling` | 2026-10-20 | — | [FORK.md](FORK.md) and `scripts/fork/{sync,rebase}.sh`: the patch-stack workflow. Never upstreamed |
| `patch/01-generation-defaults` | 2026-10-21 | Serving | `flare run --generation-defaults <JSON>` merges sampling keys, `max_new_tokens` and `chat_template_kwargs` into the package's server config (unknown key or out-of-range value is a startup error naming it). Packages keep loading |
| `patch/03-context-and-chat-template` | 2026-10-21 | Serving | `flare run --max-context-tokens <N>` lowers the per-request context (`max_sequence_tokens`); above the package's prepared context, or off its page size, is a startup error naming both. `flare run --chat-template <FILE>` replaces the package's `chat_template` asset with the file (hashed at startup); a package with no Jinja frontend is a startup error. The package file is never written |
| `patch/06-qwen38-yarn-declaration` | 2026-10-21 | Prepared (`ignition/`) | Johannes Bertens's `ec0a64f2` ([`pr-yarn4`](https://github.com/JohannesBertens/flare-local-inference/tree/pr-yarn4)), cherry-picked unchanged: `RopeScaling` declaration (factor, original context, beta_fast/beta_slow), YaRN frequency-only interpolation of the Qwen3.8 rotary tables, the `qwen3.8-flash-yarn4` alias (1,048,576 tokens), and plan/identity/limits derived from the declared context. No Helios or package-format change |
| `patch/07-rope-parameters` | 2026-10-22 | Prepared (`ignition/cli`) | `ignition export` / `ignition debug-serve` `--rope-parameters <JSON>` applies `patch/06`'s scaling to any resolved checkpoint, as a Hugging Face / vLLM YaRN `rope_parameters` object (`factor` required; `original_max_position_embeddings`, `beta_fast`, `beta_slow`, `max_position_embeddings` optional). `mscale` / `attention_factor` / unknown keys are refused; recipes that declare no rope scaling refuse the flag. Not forwarded to multi-host peer ranks |

## Retired patches

| Patch | Added | Retired | What it did | Why retired |
| --- | --- | --- | --- | --- |
| `patch/02-graph-shared-memory` | 2026-10-21 | 2026-10-22 | On package load, raised a graph kernel's `MAX_DYNAMIC_SHARED_SIZE_BYTES` to the dynamic shared memory its captured node recorded. Fixed Ignition-prepared Qwen3.8-Flash packages failing `cuGraphAddKernelNode_v2` with `INVALID_VALUE` (43 prefill nodes at 57,600 B vs an exported 49,152) | Upstream `37c87e1d` does the same: it raises a function's shared-memory allowance from its captured nodes |
| `patch/04-minijinja-empty-reverse-slice` | 2026-10-21 | 2026-10-22 | Vendored minijinja 2.24.0 with one fix: reversing an empty sequence (`[][::-1]`) rendered nothing instead of panicking. A chat template that splits off system messages and reverses the rest (froggeric's Qwen-Fixed-Chat-Templates) failed every request with a system prompt | Upstream Helios now renders templates with its own Jinja VM, whose `slice` returns an empty list for `[][::-1]`; minijinja is only a test oracle |
| `patch/05-replace-cached` | 2026-10-21 | 2026-10-22 | `ignition run --replace-cached` kept only the current launch's package in the package cache, purging other snapshots and unreferenced blobs just before export | Upstream `7d3331c5` removed `ignition run` |
| `ignition run` forwarding in `patch/01` and `patch/03` | 2026-10-21 | 2026-10-22 | `ignition run` forwarded `--generation-defaults`, `--max-context-tokens` and `--chat-template` to Flare | Upstream `7d3331c5` removed `ignition run`; the `flare run` flags remain |
| FlashInfer `flashinfer-delta-prefill-source-dependencies.patch` (Ignition image recipe, `vllm-env/build/flare-ignition/`) | 2026-10-22 | 2026-10-23 | Declared `__b12x_source_dependencies__` for the delta-prefill compile factory's computed imports (FlashInfer `0765eaf1`), without which every Qwen3.8 preparation failed in "Prepare and tune kernels" | Upstream's FlashInfer pin `9c9e94ef` (Flare `c922eb07`) declares the same four dependencies |
| FlashInfer `flashinfer-qsa-singleton-default.patch` (Ignition image recipe) | 2026-10-22 | 2026-10-23 | Kept QSA at its single `warps=2` configuration at the default autotune effort, because Ignition's Qwen3.8 QSA request had no benchmark and multi-candidate preparation failed | Upstream `aca7888f` gives Ignition representative QSA tuning workloads, so the candidates race properly; keeping the patch would suppress that tuning |
| `patch/08-docker-context-templates` | 2026-10-22 | 2026-10-26 | Admitted `ignition/recipes/{qwen38,step5,kimi3}/assets/chat_template.jinja` into the Docker build context and copied them beside `helios/` in the build stage, because `helios/src/frontend/templates.rs` `include_str!`s them and upstream's `.dockerignore` excluded all of `ignition/` (since `947a5a6d`) | Upstream `230c5b40` carries the template assets in its Docker context |
| `patch/09-forward-storage-fit` | 2026-10-27 | 2026-10-28 | A cached compiled forward whose shared-storage bases needed more bytes than the live allocation raised `BindingMismatch` and recompiled, instead of failing in `as_strided` (`setStorage … out of bounds`) | Upstream `317c1ecc` binds compiled storage as regions and preserves storage mutations without cloning whole buffers, so restoring a cached forward onto a smaller allocation now succeeds: in-image on `local/flare-ignition:ec2f234d` (with the patch still applied, upstream `56f5702a`, FlashInfer `f91f257e` from `7c1a9fde`) the four-allocation cycle restores with correct outputs and recompiles `[1,1,1,1]` — the guard never fires and the patch's regression test (which asserted `[1,2,2,2]`) fails on the absence of recompiles alone |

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
