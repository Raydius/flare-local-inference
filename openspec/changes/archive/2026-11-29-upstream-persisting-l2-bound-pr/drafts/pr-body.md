## Why

`flare run` fails at GPU initialisation when a core exported on one GPU of compute capability 12.0 (SM120) is loaded on another SM120 GPU with a smaller L2 cache:

```
[  FAILED  ] Initialize GPU.  0.2s
Error: cuCtxSetLimit failed (1, CUDA_ERROR_INVALID_VALUE): invalid argument
```

Helios admits a core by compute capability, then replays the CUDA context limits the core recorded at export with `cuCtxSetLimit`. One of those limits, the persisting L2 cache size (`CU_LIMIT_PERSISTING_L2_CACHE_SIZE`), has a maximum that differs between devices of one compute capability. The driver rejects a request above the device's maximum.

Export records the limits of the context it ran in. On an RTX PRO 6000 Blackwell the context default for this limit is 25,165,824 bytes (`cuCtxGetLimit`), so a core exported there records that size. A GeForce RTX 5060 Ti accepts at most 20,971,520. Both cards report compute capability 12.0, so the core passes Helios's hardware check and then cannot create its context.

The recorded size is an upper bound on the L2 memory that access-policy windows may hold. The largest size the serving device accepts is therefore the closest setting to the exported one, and choosing it needs no added metadata, flag, or policy.

## What changed

Before this change, Helios passed every recorded limit to the driver unchanged, in two loops in `helios/src/runtime_core/mod.rs`:

- one on the context Helios creates, during "Initialize GPU";
- one in `apply_context_settings`, for the paths a core takes when it declares a persistent worker: the retained primary context, and the worker and compute contexts of the persistent-worker partition.

Both now call one function, `apply_context_limits`. It requests each recorded limit and lowers only the persisting L2 size, to the serving device's `CU_DEVICE_ATTRIBUTE_MAX_PERSISTING_L2_CACHE_SIZE`. The attribute is read only when a core records that limit, and `apply_context_settings` takes the device for the query.

The other recorded limits are requested as before. A core served on the device it was exported from requests the size it requested before, so existing cores load unchanged, with no re-export. `docs/runtime-core-design.md` states the bound.

## Result

Observed: a core exported on an RTX PRO 6000 Blackwell loads and serves on a GeForce RTX 5060 Ti (16 GB), where the same launch on this branch's base commit, `59adc480f`, stops at "Initialize GPU".

Expected, not observed: a retained primary context and persistent-worker contexts go through the same function and should load the same way. Neither was loaded on a device below the recorded size.

Not measured: throughput on the smaller device. The limit bounds how much L2 memory a caching hint may hold, so a reduced limit is expected to change speed and not results; neither was compared between the two cards.

The bound is not specific to SM120. It applies on any device whose maximum is below the recorded size; only SM120 devices were observed.

## Evidence

**Device maxima.** With driver 615.71.10, `cuDeviceGetAttribute` reports a maximum persisting L2 cache size of 83,886,080 bytes on the RTX PRO 6000 Blackwell and 20,971,520 bytes on the RTX 5060 Ti. Each is 62.5 % of the total L2 cache the driver reports for the card (`CU_DEVICE_ATTRIBUTE_L2_CACHE_SIZE`: 134,217,728 and 33,554,432 bytes).

**Load on the RTX 5060 Ti.** The test core is a 7.5 GB single-rank core exported on the RTX PRO 6000 from a text-only Qwen3.5-9B recipe that is not in `hyperflare-recipes`. Its manifest records the persisting L2 cache size (limit id 6) as 25,165,824. Both runs used `flare run CORE --memory-limit 0.88 --max-concurrency 2 --kv-cache-limit concurrency`:

| `flare` built from | Outcome on the RTX 5060 Ti |
|---|---|
| `59adc480f` (base of this branch) | stops at "Initialize GPU" with `cuCtxSetLimit failed (1, CUDA_ERROR_INVALID_VALUE)` |
| `9b20aad30` (this branch) | starts the server; a Completions request for "The capital of France is" returns HTTP 200 with " Paris."; exits 0 on SIGTERM |

This core declares no persistent worker, so the load exercised the context Helios creates. Because the core comes from a recipe outside `hyperflare-recipes`, the run shows context configuration at load, and nothing about any upstream recipe on this card.

**Unit tests.** Three tests drive `apply_context_limits` with recording closures: a recorded stack size passes through unchanged; a recorded persisting L2 size of 25,165,824 is requested as 20,971,520 against that device maximum; the device is not queried when no persisting L2 size is recorded.

**Helios suite.** `cargo test --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server` reports 1808 passed and 10 failed on this branch, and 1805 passed and 10 failed on `59adc480f`; the difference is the three added tests. The same 10 tests fail on both. Nine need chat templates that were not supplied through `FLARE_TEST_TEMPLATE_DIR`, and one expects a permission error that the root user of the Docker container the suites ran in does not get. The other crates' suites were not run; the change touches only Helios.

## Cards this applies to

The bound takes effect on any device whose `CU_DEVICE_ATTRIBUTE_MAX_PERSISTING_L2_CACHE_SIZE` is below the size a core records. For a core exported on an RTX PRO 6000 Blackwell that size is 25,165,824 bytes.

**Tested:** GeForce RTX 5060 Ti, 16 GB (GB206, 32 MiB of L2, maximum 20,971,520).

**Expected to need it, not tested.** These cards have 32 MiB of L2 or less according to the cited source; sources that print "MB" are read as MiB. If the 62.5 % ratio measured on the two cards above holds, their maximum is 20,971,520 bytes or less.

| Card | Chip | L2 cache | Source |
|---|---|---|---|
| GeForce RTX 5060 | GB206 | 24 MB or 32 MB (sources disagree) | [Tom's Hardware](https://www.tomshardware.com/pc-components/gpus/nvidia-announces-geforce-rtx-5060-ti-and-rtx-5060-starting-at-usd379-and-usd299), [PC Gamer, comparison table of its RTX 5050 review](https://www.pcgamer.com/hardware/graphics-cards/nvidia-rtx-5050-review-palit-dual-edition) |
| GeForce RTX 5050 | GB207 | 24 MB or 32 MB (sources disagree) | [PC Gamer](https://www.pcgamer.com/hardware/graphics-cards/nvidia-rtx-5050-review-palit-dual-edition), [Mezha](https://mezha.ua/en/articles/geforce-rtx-5050-na-comu-vzagali-mozhna-grati-303167/) |
| GeForce RTX 5070 Laptop | GB206 | 32 MiB | [Notebookcheck](https://www.notebookcheck.net/Nvidia-GeForce-RTX-5070-Laptop-Benchmarks-and-Specs.934942.0.html) |
| GeForce RTX 5060 Laptop | GB206 | 32 MiB | [Notebookcheck](https://www.notebookcheck.net/Nvidia-GeForce-RTX-5060-Laptop-Benchmarks-and-Specs.934941.0.html) |
| GeForce RTX 5050 Laptop | GB207 | 32 MiB | [Notebookcheck](https://www.notebookcheck.net/Nvidia-GeForce-RTX-5050-Laptop-Benchmarks-and-Specs.934804.0.html) |
| RTX PRO 1000 Blackwell Laptop | not stated | 32 MiB | [Notebookcheck](https://www.notebookcheck.net/Nvidia-RTX-PRO-1000-Blackwell-Generation-Laptop-Benchmarks-and-Specs.997331.0.html) |
| RTX PRO 500 Blackwell Laptop | not stated | 24 MiB | [Notebookcheck](https://www.notebookcheck.net/Nvidia-RTX-PRO-500-Blackwell-Generation-Laptop-Benchmarks-and-Specs.997332.0.html) |

**Not expected to need it.** NVIDIA's architecture documents give 48 MiB of L2 for the RTX 5070 and 5070 Ti, 64 MiB for the RTX 5080, and 96 MiB for the RTX 5090 ([GeForce Blackwell architecture](https://images.nvidia.com/aem-dam/Solutions/geforce/blackwell/nvidia-rtx-blackwell-gpu-architecture.pdf)). At the same ratio their maxima are 31,457,280 bytes or more, above the 25,165,824 bytes an RTX PRO 6000 core records. A core that recorded a larger size could still exceed them, and the bound would then apply there too.

**Not listed.** No citable L2 cache size was found for the desktop RTX PRO 5000, 4500, 4000, 4000 SFF, or 2000 Blackwell, or for the RTX PRO 2000 Blackwell Laptop.

The list covers the L2 limit only. Whether a given core fits a card's memory, and whether the PCI-id platform table in `helios/src/core/naming.rs` recognises the card, are separate questions this PR does not change.

Discord: djRadRacer

🤖 Generated with [Claude Code](https://claude.com/claude-code)
