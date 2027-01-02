# Follow-up items

Miscellaneous follow-up work. Keep entries brief and link to the design or performance note that holds the detail; remove entries as work completes (see [AGENTS.md](../AGENTS.md#task-tracking)).

Recipe-specific items are in the recipes fork's [`docs/TODO.txt`](https://github.com/Raydius/hyperflare-recipes/blob/deploy/docs/TODO.txt).

## Open

- [ ] Establish CUDA's stack-accounting contract for driver-provided `vprintf`
      beyond caller ELF metadata, including printf followed by a trap and printf
      returning to computation. Qualify primary and Green Context execution on
      supported Windows/Linux drivers and architectures before treating its
      exclusion in `runtime_core/stack_limit.rs` as a proven portable bound or
      allowing automatic sizing to lower a printf-bearing core's recorded limit.

- [ ] Validate `eos::map_host` (#616) on 16 KiB and 64 KiB base-page ARM64 Linux
      kernels (4 KiB ARM64 Linux GB10 `flare run --prefix-cache-memory --prefix-cache-disk`
      THP `enabled=madvise, defrag=madvise` unfragmented/fragmented startup A/B
      and live ConnectX-7 RDMA `ibv_reg_mr` registration are qualified). Also
      audit `selene-manager/src/arena.rs` for unconditional `MADV_HUGEPAGE`
      under synchronous THP defragmentation.

- [ ] Restore the host copy substitution and history drafts that upstream `c146d7be6`
      (#620) removed: the copy curve and mask argument of `AcceptanceProfile::observe`,
      `Scheduler::history_proposal`, `helios/src/scheduler/decoded_history.rs`,
      `flare run --history-drafts`, and the MiMo V2.6 Pro and Nemotron 3.5 Bolt copy
      buffers. Rebase them onto the scheduler #644 and #645 rewrote (`policy.rs`,
      `rounds.rs`, `utility.rs`, `cost.rs`) and relax the export rejection in
      `heliopause/src/export/binding.rs`. Remove when the retired rows' probes pass on the
      new base and the fixed-7 A/B of `qualify/results/dflash2-history-drafts/` reproduces.

- [ ] Export and serve the operator's Qwen profiles and Elephant-1 (re-export required on
      `v0.8.0-r1` or later because upstream `#1140`, `#1336`, and `v0.8.0` `#1525` claimed
      `FrontendContract` fields 11, 12, and 13 for `speech`, `reasoning_effort`, and `encode`,
      moving `block_end_marker` to field 100) on `v0.8.1-r1`. Muse Glimmer 1.5 QAD
      (`gb202-tp1-202701020856`, plus `0.8.0-r2`-exported `gb202-tp1-202612302036`) and
      NemoChonk Nano 95B (`gb202-tp1-202701021005`) exported and served live on RTX PRO 6000 on
      `v0.8.1-r1`; retired `WindowedPatch` cores at tags `13`/`12`/`13` and legacy pre-`v0.7.6-r1`
      tag-11/tag-12 cores are refused at load.

- [ ] Track upstream documentation drift in `hyperflare-recipes` `docs/models/mistral.md`:
      lines 163–168 at upstream recipes `4e75c2446` still document only the pre-merge `< 10%`
      dead-column threshold for `--moe-w2-compact auto` (claiming all 29 Nano MoE layers use
      `e3m1`) and describe `e3m1` as mantissa truncation. FlashInfer `1ee25b642` (`48dec6613`,
      `_mistral5_compact.py:439-493`) also requires `global_max_span <= 7 and global_max_e <= 254`
      for `e3m1` (placing 16 of 29 Nano MoE layers in 6-bit `e4m1` and 13 in 5-bit `e3m1`), and
      both formats keep the full 1-bit mantissa while differing in exponent range. Do not patch
      this upstream-owned file in the fork; remove this entry once upstream updates
      `docs/models/mistral.md`.

- [ ] Run the checks the move to upstream `20239649f` (`v0.8.1` plus fourteen commits) with
      recipes `4e75c2446` and FlashInfer `1ee25b642` (2027-01-02, `v0.8.1-r1`) did not run.
      Remove a line when its check passes on this base.
      - GPU and tensor-parallel suites (`FLARE_RUN_CUDA_TESTS=1`, `FLARE_RUN_TP_CUDA_TESTS=1`),
        skipped because the move's gate runs in CPU-only containers.
      - The `#[ignore]`d Helios tests requiring a CUDA device, exported core, or unmounted
        checkpoint snapshot (`133` skipped in `helios`), and the `30` failures that reproduced
        identically on unmodified upstream `20239649f` + `4e75c2446` (`28` `recipes-pytest`,
        `1` `helios`, `1` `flare-cli`; `0` `--without-template` `NOT RUN` tests).
      - Any model other than Muse Glimmer 1.5 QAD (`gb202-tp1-202701020856`) and NemoChonk Nano
        95B (`gb202-tp1-202701021005`) on `v0.8.1-r1` (Elephant-1 needs a new export for
        `FrontendContract.block_end_marker` field 100; Qwen models and published core
        `raydollete/Qwen3.8-Flash-Next-HyperFlare-A16-Abliterated-1M` untested on `v0.8.1-r1`).
      - Multi-GPU (TP > 1) export/serving, context beyond 192K on NemoChonk Nano 95B, long-context
        retrieval on `gb202-tp1-202701020856`, and formal `cargo kani` / TLA+ lifecycle harnesses.
      - RTX 5060 Ti serving on `v0.8.1-r1` and threading `patch/03` `--max-context-tokens` into
        upstream `#1178`'s `LoadOptions`.
      - GitHub Actions workflow runs for `.github/workflows/container.yml` and
        `.github/workflows/release.yml` on tag `v0.8.1-r1`.

- [ ] Run the checks the move to upstream `73a95ac8c` (`v0.8.0`) with recipes `2bbdfb347` and
      FlashInfer `43299d52f` (2026-12-28, `v0.8.0-r1`) did not run. Remove a line when its check
      passes on this base.
      - GPU and tensor-parallel suites (`FLARE_RUN_CUDA_TESTS=1`, `FLARE_RUN_TP_CUDA_TESTS=1`),
        skipped because the move's gate runs in CPU-only containers.
      - The `#[ignore]`d Helios tests requiring a CUDA device, exported core, or unmounted
        checkpoint snapshot, and the 16 failures that reproduced identically on unmodified
        upstream `73a95ac8c` + `2bbdfb347` (14 `recipes-pytest` including
        `test_diagnostic_admission_rejects_insufficient_execution_backing` and 7 template-byte
        checks, 1 `helios`, 1 `flare-cli`).
      - Any model other than Muse Glimmer 1.5 QAD on `v0.8.0-r1` (Elephant-1 needs a new export
        for `FrontendContract.block_end_marker` field 100; Qwen models untested on `v0.8.0-r1`).
      - Context beyond 124K tokens on `gb202-tp1-202612290416`, the steering effect itself
        (measured output delta between scales 0 and 1), and multi-GPU export/serving.
      - Muse Glimmer QAD GPU loader tests and CUDA steering tests (skipped by operator
        decision on 2026-12-29).
      - RTX 5060 Ti serving on `v0.8.0-r1` and threading `patch/03` `--max-context-tokens` into
        upstream `#1178`'s `LoadOptions`.
      - GitHub Actions workflow runs for `.github/workflows/container.yml` and
        `.github/workflows/release.yml` on tag `v0.8.0-r1`.

- [ ] Run the checks the move to upstream `706fdae0f` (`v0.7.10` plus one commit) with recipes
      `92d9f7f3f` and FlashInfer `c0f8a318` (2026-12-23, `v0.7.10-r1`) did not run. Remove a line
      when its check passes on this base.
      - GPU and tensor-parallel suites (`FLARE_RUN_CUDA_TESTS=1`, `FLARE_RUN_TP_CUDA_TESTS=1`),
        skipped because the move's gate runs in CPU-only containers.
      - The `#[ignore]`d Helios tests requiring a CUDA device, exported core, or unmounted
        checkpoint snapshot, and the `muse_spark` template, whose own repository is gated.
      - Container-environment failures that reproduce identically at baseline and gate
        (`selene`, `selene-manager`, `helios`, `flare-cli`, `flare-code`, core and recipes
        `pytest`), plus `FLARE_TEST_TEMPLATE_DIR` preparation for the gated templates.
      - Exports and served checks for every profile on the release image
        (`local/flare-ignition:0.7.10-r1`), including the `patch/03`
        `--max-context-tokens` load-time-solver limitation.
      - GitHub Actions workflow runs for `.github/workflows/container.yml` and
        `.github/workflows/release.yml` on tag `v0.7.10-r1`.

- [ ] Run the checks the move to upstream `d4d904ed8` (`v0.7.8` plus thirteen commits) with recipes
      `00a856af7` and FlashInfer `c0f8a318` (2026-12-21, `v0.7.8-r1`) did not run. Remove a line
      when its check passes on this base.
      - GPU and tensor-parallel suites (`FLARE_RUN_CUDA_TESTS=1`, `FLARE_RUN_TP_CUDA_TESTS=1`),
        skipped because the move's gate runs in CPU-only containers.
      - The `#[ignore]`d Helios tests requiring a CUDA device, exported core, or unmounted
        checkpoint snapshot, and the `muse_spark` template, whose own repository is gated.
      - The container-environment failures that reproduce identically at baseline and gate:
        `selene` (192 ids, `io_uring` blocked under default container seccomp), `selene-manager`
        (63 ids), `helios` (41 ids), `flare-cli` (1 id, root-writable `chmod 0555` test),
        `flare-code` (26 ids, `unshare` blocked under default container seccomp), core `pytest`
        (4 ids), and recipes `pytest` (15 ids).
      - Checkpoint-backed `elephant1` tests requiring mounted local snapshots and a CUDA
        device (`muse_glimmer` checkpoint-backed CPU tests passed and a 1M BF16-KV core
        `gb202-tp1-202612221008` exported and served on RTX PRO 6000).
      - GitHub Actions workflow runs for `.github/workflows/container.yml` and
        `.github/workflows/release.yml` on tag `v0.7.8-r1`.

- [ ] Run the checks the move to upstream `b4f58df66` (`v0.7.6`) with recipes `5baddad9`
      (2026-12-17) did not run. Remove a line when its check passes on this base.
      - GPU and tensor-parallel suites (`FLARE_RUN_CUDA_TESTS=1`, `FLARE_RUN_TP_CUDA_TESTS=1`),
        skipped because the move's gate runs in CPU-only containers.
      - The 115 `#[ignore]`d Helios tests requiring a CUDA device, exported core, or unmounted
        checkpoint snapshot, and the `muse_spark` template (403-gated on Hugging Face).
      - The 356 `io_uring` `cargo test` IDs across `selene` (189), `selene-manager` (127), and
        `helios` (40) that fail identically at baseline and gate (`Operation not permitted` under
        default container seccomp).
      - Checkpoint-backed `elephant1` and `muse_glimmer_1_5_nvfp4` tests requiring mounted local
        snapshots (`FLARE_MUSE_GLIMMER_SNAPSHOT`) and a CUDA device.
      - GitHub Actions workflow runs for `.github/workflows/container.yml` and
        `.github/workflows/release.yml` on tag `v0.7.6-r1`.

- [ ] Run the checks the move to upstream `e6ec8ebc0` (`v0.7.7` plus five commits) with recipes
      `e9c79ae37` (2026-12-19, gated pair `e74948131` / `3c1ce21b7`) did not run. Remove a line
      when its check passes on this base.
      - GPU and tensor-parallel suites (`FLARE_RUN_CUDA_TESTS=1`, `FLARE_RUN_TP_CUDA_TESTS=1`),
        skipped because the move's gate runs in CPU-only containers.
      - The `#[ignore]`d Helios tests requiring a CUDA device, exported core, or unmounted
        checkpoint snapshot (75 ignored at gate, 74 at baseline), and the gated `muse_spark`
        template (401 Unauthorized in the unauthenticated container environment; the gate
        downloaded 12 template files and the baseline downloaded 10).
      - The `cargo test` IDs failing under the container environment: `selene` (194 ids at both
        baseline and gate), `selene-manager` (57 at baseline, 58 at gate where the single extra
        ID `disk::tests::recover_releases_namespace_directory_flock_while_extents_remain_held`
        passed 1/1 on targeted rerun), `helios` (41 at both), and `flare-cli` (1 at both,
        `distribution::cache_tests::unreadable_marker_directory_still_serves_the_verified_rank`),
        plus the core `tests/preparation` pytest IDs (5 at baseline, 7 at gate — the 2 extra
        `test_forward_compile_options.py` failures are live host `MemAvailable` < 8,192 MiB
        headroom errors in untouched upstream code while the serving container ran) and the 8
        recipe pytest IDs failing identically at baseline and gate (baseline 9;
        `test_pyproject_tracks_upstream_main_and_exact_pins_linux_cublas` passes on the fork).
      - Checkpoint-backed `elephant1` and `muse_glimmer_1_5_nvfp4` tests requiring mounted local
        snapshots (`FLARE_MUSE_GLIMMER_SNAPSHOT`) and a CUDA device.
      - GitHub Actions workflow runs for `.github/workflows/container.yml` and
        `.github/workflows/release.yml` on tag `v0.7.7-r2`.

- [ ] Thread `flare run --max-context-tokens <N>` (`patch/03`) into `LoadOptions` before
      `NativeModel::load_agreeing` (`flare-cli/src/main.rs:391,426,486`) so upstream `#1178`'s
      default discrete `KvCacheExtend::Auto` floor sizes against the capped context instead of the
      core's full prepared context (until then, pass `--kv-cache-extend off` when capping a 1M
      core to avoid sizing host-RAM extension for the full 1M context).

- [ ] Fix the two import errors in upstream code that the move carried unchanged, so the release
      review sees a clean tree: `qualify/graph_execution.py:237` imports
      `hyperflare_recipes.recipes.qwen38.gdn`, a module the recipes tree does not have, and
      `hyperflare_recipes/recipes/inkling2_parallax/recipe.py:25` imports `Speculation` from
      `ignition.declaration` in the fallback branch, where core exports `SpeculationParameters`
      from `ignition.parameters`. Both files are upstream's own at recipes `e9c79ae37` and read the
      same way there and on the fork, so neither is a move regression.

- [ ] Record the first `qwen38` export on this base against the pre-move figures. Upstream recipes
      `458ff567` (#108) changed the `qwen38` prepared-core identity, so a core exported before the
      move is re-keyed and any re-tuning expectation follows that commit; and upstream `37fe34ed`
      replaced the fork's fused multiply-and-sum `_correct` in
      `hyperflare_recipes/components/candidate_selector.py` with bf16 `torch.bmm` accumulation, so
      that file is upstream's blob `61cf359e` and the fork's Inductor lowering hint on the path is
      gone. The export-time effect of that retirement is the operator watch
      [FORK.md](../FORK.md) step 9 names.

- [ ] Run the recipes fork's `tests/frontend/test_muse_glimmer.py::test_native_muse_glimmer_chat_matches_checkpoint`.
      It builds `helios/Cargo.toml` from the recipes repository's root, which holds no Helios,
      as upstream's native frontend tests there do — `tests/frontend/test_muse_spark.py` reads
      `helios/Cargo.toml` from the recipes root (`e9c79ae37:tests/frontend/test_muse_spark.py:27,150`)
      — and both cases skipped in the move's CPU run for their missing pinned checkpoint assets.
      Remove when those tests locate the core's Helios crate and
      the Glimmer case passes against the checkpoint.

- [ ] Readmit a request to a served Elephant-1 core after preemption, a thinking-budget park or
      a grammar transition, with a prompt that holds the block-end marker. Unit tests cover
      the continuation validation and the block-end anchor; no served readmission has run.

- [ ] Run the Kani sequential proofs, `cargo kani --manifest-path helios/Cargo.toml --lib`.
      `cargo-kani` is not installed on this host, and the move changed completion-vector and
      span validation paths. Remove when the harnesses run on the replayed tip.

- [ ] Run the two Muse Spark checkpoint tests, `recipient_request_preparation_preserves_protocols_tools_and_continuation`
      and `recipient_headers_constrain_checkpoint_answers_and_tool_recipients` in `helios/`. Both
      are `#[ignore]`d and need `FLARE_MUSE_SPARK_SNAPSHOT` naming a directory with the model's
      `tokenizer.json`; the first also reads `tokenizer_config.json` and the chat template, which
      `scripts/fork/gate.sh` prepares from a public copy. Remove when both pass.

- [ ] Run FlashInfer's kernel-family GPU tests and the Gated DeltaNet operator GPU tests on
      the pinned revision `52c07864`. Upstream #215 (`adb09a827`) accepts two value
      heads per key head, which Elephant-1 needs, and no GPU test has run on it at
      Elephant-1's geometry. On the earlier `d0301ec6` the family tests failed 13 of 1,250
      cases (the same 13 as on `675984cd`). Remove when both GPU suites run on the locked
      revision.

- [ ] Scope or justify the five b12x compile factories upstream added without a
      preparation-scope memo: `compile_selected_gather`, `compile_swiglu_down`,
      `compile_mxfp8_tc_gemv`, `compile_grouped_woa_tc_gemv` and `_compile_fused_verify`.
      The fork's carried inventory guard records them as exceptions; remove when each is
      decorated or has a stated reason upstream.

- [ ] Load a core on a GPU whose maximum persisting L2 cache size is below the size the core
      records, on the two paths that apply context limits for a core declaring a persistent
      worker: a retained primary context, and the worker and compute contexts of the
      persistent-worker partition (`apply_context_limits` in `helios/src/runtime_core/mod.rs`).
      The unit tests drive that function with recording closures, and no core has been loaded
      on such a device on either path. An RTX 5060 Ti (maximum 20,971,520 bytes) loading a core
      exported on an RTX PRO 6000 (25,165,824) is one such pair.

- [ ] Decide whether a depth that offered a history copy belongs in the acceptance population fed
      from GPU confidence (`observe_packed_forecasts` in `helios/src/scheduler/rounds.rs`). The
      host-estimated population leaves copied depths out; the GPU-confidence path records the
      confidence head's prediction for every reported depth, and the effect of copies on it is not
      measured. The per-request confidence calibration collected beside the host population in
      `helios/src/scheduler.rs` pairs each offered depth's outcome with that prediction and also
      takes copied depths; the same decision covers it.

- [ ] Serve a core that declares a block-end marker and prepares terminal prefill graphs.
      `scheduler::policy_tests::terminal_prefill_chunks_never_divide_an_atomic_span` checks the
      chunk ends on CPU; no served request has run atomic prefill spans through a `TerminalPrefill`
      graph.

- [ ] Prepare a core from the reproduction arguments a checkpoint-directory core records. The
      preparation record of the Flash Next core exported on `9375d679` from a YaRN checkpoint
      directory holds `--recipe qwen38`, `--force-moe-decode-a16`, `--speculative-method dflash2`
      and the draft folder's name, and `tests/cli/test_reproduction_arguments.py` checks `--recipe`
      on two synthetic recipes; no core has been prepared from recorded arguments and compared with
      the core that recorded them.

- [ ] Reset the committed `0.5.0-r1` package versions in `flare-cli/Cargo.{toml,lock}`,
      `flare-winui/bridge/Cargo.{toml,lock}`, and `flare-winui/launcher/Cargo.{toml,lock}` back
      to `0.0.0`, and run `.github/workflows/container.yml` and `.github/workflows/release.yml`
      on GitHub for `v0.7.6-r1` or the next revision tag. Both workflows passed all Linux
      (x86_64 and arm64), Windows (x64 and arm64), image-check, and publication jobs on
      `v0.3.2-r1` and `v0.4.1-r1` (`v0.4.1-r1` published as Latest), `container.yml` passed on
      `v0.5.0-r1`, `release.yml` failed its `scripts/set_release_version.py --check 0.0.0` gate
      on `v0.5.0-r1` because `b95c00794` committed `0.5.0-r1` into those Cargo files, and
      `v0.7.6-r1` (tag pushed 2026-12-18) has no recorded GitHub Actions run. Remove when
      `scripts/set_release_version.py --check 0.0.0` passes on `deploy` and both workflows
      succeed on a current revision tag.

- [ ] Measure the peak memory of a cold build of the serving image (`docker build` of `Dockerfile`).
      The build of the tree stamped `0.4.1-r1` reused BuildKit's cached Cargo output and finished
      in about one minute, so it does not bound a build without that cache.

- [ ] Report FlashInfer's 13 failing tests for the kernel families `qwen38` prepares. On the pin
      `Raydius/flashinfer@d0301ec6` and on `675984cd`, run on an RTX 5060 Ti: nine
      `test_mtp_feedback.py` cases read `Binding.execution`, which upstream's `Binding` lacks; two
      `test_gemm_mxfp8_linear.py` cases call `quantize_block_fp8_linear_input_mxfp8` without its
      required `plan`; `test_quantized_graph_and_dispatch[mxfp8]` expects the `auto` path, which
      takes A16 for 9 rows, to equal the `quantized` path exactly; and
      `test_a16_expanded_scales_reuse_the_planned_launch_for_live_counts` matches the native output
      exactly but finds a staging buffer unwritten. Close when upstream FlashInfer fixes or removes
      them, or a pin passes them.

- [ ] Load the published core `raydollete/Qwen3.8-Flash-Next-HyperFlare-A16-Abliterated-1M`,
      exported with `v0.3.2-r2`, on the `v0.7.6-r1` serving image and serve a request. Every
      engine version must load cores of earlier versions; this pair has not been run.

- [ ] Make `hub::tests::warm_download_repairs_corrupt_entry_from_signed_source` in the `flare`
      crate independent of timing. It failed once in a full `cargo test --manifest-path
      flare/Cargo.toml` run on `21a18ffb2` with "file identity request failed: connection
      failed" from its local test server, and passed in the next five runs alone in the same
      image; it passed in the full-crate runs of the move's baseline and gate images at upstream
      `86018cf1` (2026-12-09). Remove when it passes repeated full-crate
      runs.

- [ ] Make `a_freed_window_credit_is_granted_without_waiting_for_the_clock` in the Selene manager
      tests independent of timing. It failed in one run of `cargo test --manifest-path
      selene-manager/Cargo.toml --features test-support` in a container limited to 8 CPUs and passed
      in every other run of that command, on a tree that changes no file of that crate.

- [ ] Make `test_pool_and_compiler_entry_pass_policy_without_mutating_defaults` in
      `tests/preparation/test_forward_compile_options.py` independent of the container's free
      memory, which it reads. It failed in one CPU container run and passed in the following run,
      between which no preparation code changed.

- [ ] Fix native TP4 shutdown reporting "free(): double free detected in tcache 2"
      after server drain with Inkling 2 cores. Reproduces with compiled and
      uncompiled graphs; preserve the successful request drain and GPU release.
      (`helios::os::cuda_library()` now caches and pins `libcuda.so.1` via
      `OnceLock` + `RTLD_NODELETE` so production `helios` paths never call
      `dlclose("libcuda.so.1")`; live 4-GPU Inkling 2 TP4 drain verification
      is still required.)

- [ ] Qualify `strict: true` function tools on a TMLv0 core (ToolParserKind::TmlJson,
      e.g. Inkling 2) served by `flare run`. Check Chat Completions and Responses,
      buffered and streamed, including max_tokens and max_output_tokens truncation.
      Close when a served TMLv0 core passes those checks and the result is recorded.

- [ ] Make test_explicit_worker_budget_compiles_and_replays_a_catalog account for
      host memory admission. Its nine-worker assertion requires 296 GiB available
      under the 32 GiB worker allowance and 8 GiB headroom; smaller hosts admit fewer.

- [ ] Add metadata-only publisher-key review for legacy cores whose verification
      opens companion files before acquisition has fetched them. The desktop key
      import dialog verifies payload-core catalogs before downloading companions;
      legacy review still requires the files that VerifiedCore::open reads.
      Verify a legacy acquisition with an unknown key and missing companions.

- [ ] Report rebuild_weights for payload cores in flare inspect --json.
      Payload inspection reports the selected deployment's rebuild manifest but
      leaves each rank's rebuild_weights unset, so the JSON reports null. Remove
      when payload and logical-resource cores report the same per-rank counts
      for one rebuild manifest.


- [ ] Preflight file-descriptor capacity before TP core assembly opens every
      payload file and cache lease. Report the required limit before partially
      assembling ranks; see heliopause/src/export/core.rs and model-preparation.md.

- [ ] Prevent healthy TP forward compilation from exhausting the two-hour Gloo
      timeout in ForwardCache._prepare_ranks when idle ranks gather outcomes.
      Preserve compiler failure and dead-peer detection while waiting for work.

- [ ] Restore loading and serving for cores with separate proposal and verification
      graphs, whose operation identifiers 10, 11, and 13 are reserved in
      helios/proto/runtime_core.proto. Validate their original captured graphs
      through native serving without re-export or re-signing.

- [ ] Review threaded-rank rejection state in helios/src/execution/threaded.rs
      and helios/src/execution/threaded/protocol.rs beyond the bounded
      DispatchRing.tla and RankProtocol.tla models: verify agreement/timing
      rejection after pop_completed_front and poison handling through poll_ranks
      and close against real CUDA executors.

- [ ] Qualify actual threaded executor completion and shutdown on assigned CUDA
      devices after peer validation failure, local backpressure cancel, failure
      after local enqueue, cancellation, and poison. Verify completion/drain
      signals cover every participating rank and protect graph/cache/input-frame
      storage through its final use. Extend helios/src/execution/threaded/cuda_tests.rs;
      see verification/helios-lifecycle/README.md#assumptions-and-limits.

- [ ] Check socket rank coordination in helios/src/execution/parallel.rs beyond its
      extracted protocol.rs bookkeeping helpers: cover the socket I/O and peer
      control loop against readiness, completion identity/order, partial dispatch,
      and drain/release invariants.

- [ ] Qualify measured-work checkpoint selection and history-rewrite reuse through
      Qwen, GLM, DeepSeek, MiMo, Step, and Nemotron services with warm timing
      catalogs, host copy-out pressure, and tensor-parallel execution. See
      gpu-prefix-cache.md#exact-endpoint-capture and scheduling-runtime-design.md.

- [ ] Correct the 10-byte core payload fixtures in Orbit agent tests
      running_groups_are_stopped_and_outlive_their_controller_session and
      groups_run_together_on_disjoint_gpus_and_status_lists_them; their transfer
      ranges and file-size assertions currently require 13 bytes.

- [ ] Validate multi-window image prefill, prefix skipping, and CPU record reuse
      through DeepSeek, MiMo, Kimi, and Nemotron services. Extend Step TP4 coverage
      to host cache tiers and image-request preemption, cancellation, and shallower
      restore. See prefix-cache-offload.md.

- [ ] Make test_cache_memory.py's reservation workload force checkpoint backing
      reclamation under growable admission. Large output limits alone do not
      reserve their full page extent; the resident-prompts case exercises pressure.

- [ ] Validate the mDNS advertisement of a serving endpoint through `flare run`
      with a loaded core on Linux, and through `flare run` and the desktop
      application on Windows, where flare/src/mdns.rs is type-checked only. See
      api.md#mdns-advertisement.

- [ ] Orbit Phase 2 hardware qualification: qualify direct-rail RDMA
      `FABRIC_CHECK` and hardware transit forwarding on 3- to 4-node RoCE
      clusters, and qualify end-to-end `flare orbit prepare` signed TP4 export +
      serving on a multi-node GPU cluster (2-host GB10 dual-rail RoCEv2
      `FABRIC_CHECK` direct RDMA one-shot QP exercise is qualified).

- [ ] Restore preparation/serving RoCE proxy parity once FlashInfer main includes
      the sequence-limit guard and protocol verification additions. The pinned
      FlashInfer proxy (flashinfer/experimental/b12x/comm/roce/_roce_proxy.c)
      declares ABI 11; helios/native/roce_proxy.c implements ABI 10 and
      helios/src/execution/roce.rs loads only cores recording ABI 9 or 10.
      Confirm with a multi-host core prepared from the pin whether serving
      rejects it. See multi-host.md#roce-ring-and-chain-transport.

- [ ] Validate the unbuffered Windows core guard and parallel disk workers with
      complete DeepSeek Engram serving and with complete Qwen PLE serving;
      fixture tests cover row delivery only. See windows.md#serve-a-prepared-core
      and cli-design.md.

- [ ] Validate Windows prefix-cache offload across the other recipes and TP ranks;
      Qwen3.8 Flash TP1 disk-only and RAM/disk round trips are the only validated
      configurations. See windows.md#serve-a-prepared-core.

- [ ] Validate numeric weight metadata in complete model exports across packed
      formats and TP ranks, including a fresh Nemotron Bolt Spark export and
      Windows text/image/speculative replay. SM103 execution and CSF repacking
      need GPU validation beyond metadata tests. See windows.md#serve-a-prepared-core.

- [ ] Validate native runtime-core export on Windows, including unbuffered
      bulk I/O, positioned tails, and cache reuse.

- [ ] Resolve fixed external-address core loading collisions: cuInit's
      randomized 8.0625 GiB host VA reservation can cover a recorded high 1 GiB
      window. test_core_replays_without_python with fixed_core_fixture.py
      and exec_handover reproduces with both Python and native exporters.

- [ ] Qualify retained graph costs and funded remeasurement in live Helios on
      multi-rank tensor-parallel and discrete-GPU deployments: idle/resume,
      concurrent decode latency, cost-change recovery, and queued generation
      transitions. Use per-fence scheduler traces and request latency
      measurements; measure GPU replay, queueing, and host planning separately.
      See scheduling-runtime-design.md#funded-timing-refresh (single-GPU GB10 /
      SM121 TP1 qualified via `retained_graph_costs_and_funded_remeasurement`
      on `NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB`: cold discovery -> persisted
      restore, C=4 concurrent decode, C=1->4->8->4->1 queued transitions, 31 s
      idle/resume past the 30 s TTL within the 0.2% funded-refresh budget bound,
      and isolated C=1 10x cost-change recovery).

- [ ] Extend the two-frame submission window to nonterminal prefill with
      device-owned continuation positions and fenced cache reservations.

- [ ] Qualify prompt scoring on remaining recipes and cache lifecycles;
      see docs/logprobs-design.md for TP4 costs and numerical limits.

- [ ] Measure cross-host rank handoff polling and completion yielding beyond
      two-host GB10 ConnectX-7 TP2 serving: 3+/4-node physical clusters (direct
      and switched) and direct end-to-end cross-rank complete-round wire latency
      separate from Prometheus GPU-only and scheduler-execution timings
      (scripts/benchmark_rank_handoff.py covers single-host loopback TCP and
      two-host GB10 TP2 DeepSeek-V4.1-Flash active decode, active prefill, and
      15 s idle serving; a separate synchronized /proc/<pid>/task/*/stat sample
      at 100 Hz SC_CLK_TCK over the same runs observed rank zero flare-model at
      20 ms/15 s idle and 10 ms sys over a 2,815 ms active decode request, and
      rank one main thread at < 10 ms / 0 ticks per 15 s idle). See
      helios/src/execution/parallel.rs and performance-work.md.

- [ ] Reduce the host-bridge cost of the 512-thread selected barrier gather for
      512-byte rows at 1 MiB per rank: 20.1% above the best measured geometry.

- [ ] Repair the Debian package build. packaging/debian/Dockerfile builds
      flare-cli/Cargo.toml without copying flare-cli/ into the build stage,
      scripts/build_deb.sh omits flare-cli from its uncommitted-change check, and
      packaging/debian/Dockerfile.dockerignore admits only
      helios/licenses/PyTorch.txt although packaging/debian/package.sh installs
      helios/licenses/*.txt. Close when scripts/build_deb.sh produces a package
      that contains every license file.

- [ ] Confirm and repair `flare orbit run ORG/NAME`. The agent's DOWNLOAD reply
      names the cache entry directory (download in flare-cli/src/orbit/agent.rs),
      the controller passes that path to STAT (resolve_core_from in
      flare-cli/src/orbit/controller.rs), and STAT accepts only a regular file.
      Close when a repository launch reaches rank start in a test.

- [ ] Reduce export memory with deferred graph executables and packed sparse
      initializers. Preflight aggregate metadata bounds before payload publication.
      Preserve core compatibility. See runtime-core-design.md.

- [ ] Extend cached-weight reuse to retained tensor ranges when allocations
      disappear or compatible views move independently. See preparation-development.md.

- [ ] Re-measure scored-prefill throughput for DeepSeek V4.1 Flash TP4 with
      requests that do not set echo. The 0.50x (K=0) and 0.37x (K=20) ratios in
      logprobs-design.md include Completions echo-array formatting.

- [ ] Make tests/server/test_coding_clients.py report or assert the codex and
      claude versions it runs. api.md states the qualified client versions and no
      test checks them.

- [ ] Decide whether default request parameters (thinking, reasoning effort,
      sampling, output limit) get a configuration mechanism beyond
      [server] thinking_token_budget. Close when cli-design.md specifies the keys
      and precedence or states that none exist.

- [ ] Qualify one-process multi-context process images beyond two GPUs: four
      ranks, graphs containing b12x spin-barrier collectives, and fixed-address
      import of a shareable handle in a second process. See same-process-tp.md.

- [ ] Verify the gb202_pcie_tp4.json profile menus by independent replay on each
      PCIe topology class, and add a procedure that regenerates the ladder files
      in ignition/preparation/ladders/; the repository has none.

- [ ] Budget the SM120 TMA tile path's device reservation, about 3.6 GiB per
      context when loaded, in the Helios memory plan, or establish that no
      prepared b12x kernel loads that path. See runtime-core-design.md.

- [ ] Publish Orbit rank files through the shared model cache in
      helios/src/core/cache.rs. The agent stores them in its own range store,
      flare-cli/src/core_cache.rs, so peer serving receivers do not read rank
      data staged by flare orbit push. See core-format-design.md and orbit.md.

- [x] Implement multi-host core rebuild (`--ranks > 1`) and unified multi-TP
      LCM core rebuild (`--tp N[,N...]`) in `ignition/cli/rebuild.py`,
      `ignition/preparation/prepared_source.py`, and
      `heliopause/src/export/lcm_atoms.rs`. See runtime-core-design.md.

- [ ] Implement per-recipe `Recipe.rebuild` callbacks in external recipe packages
      (`hyperflare-recipes`) consuming `PreparedWeightImporter`. See
      runtime-core-design.md.

- [ ] Qualify pageable single-rank disk intake on <= 16 GiB integrated hosts
      under concurrent SM87 serving: check raw and CPU-compressed checkpoint
      contents after restart, store and restore progress under contention, and
      decode latency against the isolation thresholds in prefix-cache-offload.md.
      Close when concurrent SM87 serving passes those checks.

- [ ] Complete remaining host offload isolation measurements (discrete PCIe
      single-host and multi-rank TP runs with `qualify/host_cache_isolation.py` in
      `local-inference-lab/hyperflare-recipes`, plus a matched decode-under-inbound
      p99 check and 32K cold-GPU disk-only restore). Single-GPU unified-memory
      GB10 (SM121) 600 s memory-tier and composite-store runs pass all copy-out
      and 33.9K prefill thresholds (recorded in `prefix-cache-offload.md` section 4).
      Every threshold in `prefix-cache-offload.md` section 4 must hold on discrete
      hardware before enabling derived host prefix-cache defaults (centralized
      `~/.cache/flare/prefix-cache`, discrete single-host warm DRAM with 0 on
      unified/multi-host, `--lossless-kv-compression auto`, bounded 15s-30s
      shutdown drain, and graceful degradation under tight `--memory-limit`).

- [ ] Qualify automatic embedding-table tiering (`--embedding-table-storage auto`),
      copy-engine background batch sizing, adaptive MTP verification, and RoCE
      ring/chain topology inference across Linux discrete, Windows WDDM, DGX/RTX
      Spark unified memory, and multi-host ring/chain hardware before removing
      the transitional hidden CLI overrides
      (`--[no-]embedding-table-resident-scales`, `--no-embedding-table-prefetch`,
      `--embedding-table-workers`, `--prefix-cache-background-batch-bytes`,
      `--[no-]mtp-adaptive-verification`, `--roce-ring`, `--roce-chain`,
      `--roce-proxy`, `--roce-hairpin`, `--roce-switch-only`).

- [ ] Decide whether flare-code bounds a trunk or forked worker loop that makes
      progress without repeating itself: neither the trunk turn loop nor worker
      fork loops have a round or time cap, so a turn ends only when the model
      completes (or calls `finish`), the user cancels, LoopGuard exhausts
      repetition recovery, context compaction runs, or a stream error closes it.
      Close when an action-bounded progress guard (no round that changed the
      workspace, produced a new pin, or advanced the conversation) is specified,
      or the unbounded loops are accepted.

- [ ] Decide whether flare-code delivers `AGENTS.md` files located below the
      repository root. Message 0 carries the repository root's file plus up to
      eight ancestor directories (`flare-code/src/agents_md.rs`), so a
      subdirectory file is unseen unless the model reads it, because the trunk
      does not know which subdirectories a turn will touch. Close when nested
      guidance reaches the workers that touch those subdirectories, or nested
      loading is rejected in docs/transactional-continuations.md.

- [ ] Add a fault-injection test across rank processes for sharded-store partial
      failure: when one rank fails a store, rank zero unlinks the other ranks'
      files. Only the bookkeeping has unit coverage.

- [ ] Test record sharing between a pooled instance whose ranks span hosts and a
      single-process instance of the same TP width: restore a record written by
      one into the other.

- [ ] Qualify two Flare instances sharing a compressed pool namespace across
      heterogeneous `cpu` and `gpu` modes. Put a packed checkpoint from one
      instance and restore it through the other after arena release, comparing
      with a raw restore.

- [ ] Qualify multi-host `--rank` local-disk compression (`--prefix-cache-disk`
      + `--lossless-kv-compression cpu|gpu`) on a multi-host cluster; unit tests
      cover sharded v4 store/fetch/truncate/agreement and mismatch rejection.

- [ ] Qualify multi-host `--rank` + `--prefix-cache-pool` with
      `--lossless-kv-compression cpu|gpu` on discrete SM120/SM103 clusters,
      clusters with more than two hosts, RDMA (`--rdma`) or TLS pool transport,
      and cross-mode (`ZKV1` <-> `GKV1`) restores. Spawned-process two-host
      ConnectX-7 TCP pool qualification for both `cpu` (`ZKV1`) and `gpu`
      (`GKV1`) — combined with local `--prefix-cache-disk` retirement and
      fresh-process pool-only restore — is complete on unified-memory GB10
      (SM121) hosts; see `prefix-cache-offload.md` section 0.

- [ ] Resolve pool-only host retention for ranks on separate hosts.
      prefix-cache-offload.md section 1 allows it, while ModelRuntime::start in
      helios/src/server/runtime.rs requires shard links that
      selene/src/offload/sharded.rs creates only with a record directory. Close
      when a multi-host pool-only launch serves or the documents exclude it.

- [ ] Log each Selene manager quarantine event once, as PROTOCOL.md section 7.4
      specifies; the manager logs only a failed RDMA queue-pair teardown
      (selene-manager/src/data/channel.rs).

- [ ] Cover shared-memory rank agents in the Selene manager restart hold. A rank
      agent is not written to the holders file (selene-manager/src/pool/ranks.rs),
      so a restarted manager does not hold reused regions for an agent that
      outlives rank zero. See PROTOCOL.md section 8.6.

- [ ] Add a two-host data-channel procedure over TCP and TLS, with pass
      conditions, to selene-manager/docs/qualification.md; the suites in
      selene-manager/tests/ use loopback only.

- [ ] Confirm the O_DIRECT startup-exit cause in selene-manager/docs/operating.md;
      Store::open in selene-manager/src/store.rs probes only io_uring.

- [ ] Correct comments in selene/proto/selene.proto that contradict the
      implementation: the location of instance_id and scope_id (they are in
      selene/src/shared/identity.rs), "replaced atomically" for superseded
      sessions, the size check ordering relative to pinning, GENERATION_CHANGED
      as a claim reason, and the BUDGET refusal advancing a record to the next
      tier.

- [ ] Qualify RoCE ring transport beyond GLM-5.3 Flash TP4 on four DGX Sparks:
      other recipes, TP2 and TP3, and --roce-chain on hosts cabled as a chain.
      Close each when preparation, export, native serving, signed-core
      verification, and coordinated shutdown complete on that configuration.
      See multi-host.md#roce-ring-and-chain-transport.

- [ ] Verify ConnectX-7 peer reachability and measure throughput with MTU 1500
      and MTU 9000 on switched DGX Spark fabrics before preferring an MTU in
      flare doctor, and run the local preflight on Linux RTX Spark N1X hardware.
      Verified so far: on a direct-cabled dual-rail GB10 ConnectX-7 pair
      (`rocep1s0f0` / `roceP2p1s0f0`, RoCEv2 GID index 3), `flare doctor --json`
      passes on both hosts at MTU 9000 and MTU 1500 without warning, DF-bit ping
      confirms peer reachability (`-s 1472` and `-s 8972` pass at MTU 9000;
      `-s 1472` passes and `-s 8972` fails at MTU 1500), `ib_write_bw` stays flat
      (`108.82–109.13 Gbps` at MTU 9000 vs `108.62–109.01 Gbps` at MTU 1500
      across 64 KiB, 1 MiB, and 16 MiB), and `ib_read_bw` drops ~26% at MTU 1500
      (`active_mtu` 4096 -> 1024: `108.96–109.20 Gbps` vs `80.45–80.86 Gbps`);
      on a Linux x86_64 host without a ConnectX-7 adapter (`15b3:1021`), `flare
      doctor --json` skips the `spark.cx7` check. See
      cli-design.md#54-flare-doctor.

- [ ] Qualify x86_64 RoCE serving on RDMA hardware; its coverage is functional,
      over Soft-RoCE. See multi-host.md.

- [ ] Qualify the remaining Windows serving configurations on RTX Spark N1X:
      concurrent generation, where Qwen3.8 27B requests can emit EOS early and
      tests/server/test_scheduler.py does not pass in full; repeatable loading
      of Linux-prepared cores, whose device reservations can fail with an
      address collision; and format-4 and format-6 container loading. See
      windows.md#serve-a-prepared-core.

- [ ] Give process_nonce and secret in selene/src/shared/identity.rs a Windows
      random source; they open /dev/urandom, so the selene test suite is not
      qualified on Windows.

- [ ] Run the Helios release tests on Windows once the RoCE sysfs fixture in
      helios/src/execution/roce_fabric.rs is limited to Linux. The fixture uses
      std::os::unix::fs::symlink and prevents the Windows test binary from compiling.
      Preserve LF bytes in the Kimi K3 template used by the message_boundaries
      integration test. A CRLF checkout changes the hash used by the upgrade check.

- [ ] Qualify the Windows desktop client beyond Windows 11 ARM64: x64 linking and
      inference, flare-app.exe on a machine without the development environment,
      transfer interruption, switching under load, accessibility, and recovery
      from sleep or GPU reset. See flare-winui/README.md.

- [ ] Propose a Hyperflare download counting rule in Hugging Face's library
      registry (`huggingface/huggingface.js`, `packages/tasks/src/model-libraries.ts`).
      Use the primary `model.safetensors` file and verify that a core download
      counts once without counting each companion or checkpoint shard.

- [ ] Qualify WinUI Serving GPU selection on a host with two CUDA GPUs. Load a
      single-GPU core on GPU 1, save a different selection while serving, reload,
      and verify that execution and dashboard memory move to the selected GPU.
      Repeat with reordered CUDA_VISIBLE_DEVICES and different GPU architectures
      to check device numbering, download selection, and compatibility filtering.

- [ ] Run .github/workflows/release.yml on GitHub-hosted runners through
      workflow_dispatch; it has never run there. The run must establish that
      ubuntu-24.04-arm provides Docker for the clean-container check, that both
      Windows images provide the Visual Studio components, Windows SDK
      10.0.26100.0, Clang, and winget that scripts/setup_windows.ps1 and
      flare-winui/build.ps1 expect, that the x64 desktop links, and that a hosted
      Windows session can open the desktop window. Close when one dispatched run
      passes on all four runners. See packaging-and-release.md#binary-releases.

- [ ] Review THIRD_PARTY_NOTICES.md's statement of the terms under which the
      Windows desktop archive redistributes the Windows App SDK and Visual C++
      runtime files. Close when the project owner has approved the wording.

- [ ] Run `.github/workflows/release.yml` via `workflow_dispatch`. Close when
      both `amd64` and `arm64` `.deb` install checks and the `apt-repo` signed
      index installation pass on the release runners.

- [ ] Provision `vars.FLARE_DEB_MAINTAINER`, `vars.FLARE_APT_BRANCH`,
      `secrets.FLARE_APT_GPG_PRIVATE_KEY`, and a hosting endpoint. Close when
      `publish-apt` publishes a signed index for a release tag and clients can
      install that version. See packaging-and-release.md#debian-package.

- [ ] Gate the Triton kernel-resolution freeze guard on planning state rather than module name:
      `b12x/compile_plan.py:548-556` and `:587-593` only check `b12x.*` JITs, so an unprepared
      Ignition kernel can lower during capture without `raise_if_kernel_resolution_frozen` firing.

- [ ] Retention reclaim (`b12x/compile_plan.py:141-156`, `evict_unretained_triton`) skips
      non-registered Ignition Triton kernels, so losing warp candidates stay module-loaded after
      tuning. Measure the retained footprint and decide whether Ignition kernels should join the
      reclaim.

- [ ] Give reproducer 4 in `tests/preparation/test_aot.py` a pad value other than 63 so it pins
      the destination-write ordering rule independently of the masked-fill value.

- [ ] Decide whether an XTML typed argument value that is not valid JSON is retained as
      a string, as tagged and DeepSeek string="false" values are.
      `helios/src/output/xtml.rs` fails the call with "invalid XTML JSON argument". Close
      when XTML retains the text with tests, or `docs/api.md` states that the difference
      is intended.

- [ ] Add parser-start tests in `helios/tests/parser_start.rs` for MiniMax M3, Muse
      Spark and dense Qwen3.8, whose Jinja prompts skip a marker spelled by request
      text, with each checkpoint tokenizer and prepared chat template; the test
      environment has none of them. Close when each recipe has a generation-prompt
      case and a continued-message case.

- [ ] Measure the latency and peak host memory of the extra encoding pass over a
      prompt region that spells a control, on a GB10 (DGX Spark) host. Close when
      a committed harness measures both against the headroom described at
      Frontend::push_segment (helios/src/frontend/mod.rs) and the cost is accepted
      or reduced.

- [ ] Run helios/tests/ordinary_tokens.rs against the tokenizers the test
      environment lacks: MiniMax M3, Kimi K3 and K3.1, Muse Spark, Inkling 2 and
      dense Qwen3.8, and read each one's pre-tokenizer for Metaspace (see the test
      header). Close when each passes and none uses Metaspace, or loading rejects
      one that does.

- [ ] Qualify --row-shard-prefill on SM103 GPUs and remove the SM103 planning
      refusals in recipe validators in local-inference-lab/hyperflare-recipes
      once tensor-parallel export and native serving pass on SM103.

- [ ] Qualify --row-shard-attention on SM121 and multi-host RoCE topologies, and
      on SM103 GPUs alongside --row-shard-prefill. Close each target when
      tensor-parallel export with replicated attention weights and native flare
      run serving pass on that hardware and transport.

- [ ] Measure the unresolved kernel-argument diagnostic on a four-GPU DeepSeek
      V4.1 export (issue #266) and an eight-GPU W4A8 MoE export, recording
      per-rank aligned occurrence and distinct-address counts. Close when both
      exports have run on four-GPU and eight-GPU hardware and the per-rank
      counts and printed per-kernel examples have been reviewed.

- [ ] Qualify discrete-GPU level-1 GPU sleep and wake (`/v1/sleep`, `/v1/wake_up`,
      `flare orbit sleep`, `flare orbit wake`) on a two-host physical RoCE RDMA
      deployment (host RAM weight backup and H2D restore across RoCE peers) and
      on single-host TP4 with enough free host DRAM to back up all four ranks.
      Two-host physical ConnectX-7 RoCEv2 level-2 sleep and wake (direct HTTP
      and Orbit) is qualified on unified-memory GB10 hosts, where level-1 sleep
      is rejected with HTTP 400 by design; see multi-host.md. Close when both
      discrete level-1 configurations pass end-to-end on hardware.

- [ ] Qualify live VMM KV cache resizing (`POST /v1/cache/capacity`,
      `flare orbit resize`) on exported cores served by `flare run`: a
      snapshot-aliased MLA or hybrid-attention core and a core without
      snapshot aliases, shrinking and growing under continuous decode load on
      one GPU and on a single-host tensor-parallel group of two or more GPUs.
      Record reclaimed bytes, device free-memory change, drain and VMM
      transition times, and post-grow output parity. Close when both cores pass
      on both topologies.

- [ ] Qualify live VMM KV cache resizing (`POST /v1/cache/capacity`,
      `flare orbit resize`) on discrete-GPU multi-host clusters
      (`RankExecutor::Parallel`) over RoCE. Multi-host coordination of resize
      geometry, cross-host alignment, withheld-page drain, and peer/rank-zero
      VMM unmap/remap with rollback is implemented and covered by CPU and
      loopback control-socket tests; integrated GPUs remain excluded by design.
      Close when verified end to end on a discrete-GPU multi-host RoCE cluster
      with continuous decode, device free-memory change, and post-grow parity.

- [ ] Qualify cluster placement on any count-split GB10 driver/partition build
      that reports co-scheduled alignment 2 (physical GB10 SM121 with driver
      580.196.07 / CUDA 13.0 driver API reports `smCount=48`,
      `minSmPartitionSize=8`, `smCoscheduledAlignment=8`, passes all 8
      `persistent_worker` Green Context CUDA tests across 2-way `40+8` and 3-way
      `32+8+8` count-split partitions, achieves full cluster-4 occupancy of 20
      and 16 active clusters respectively with live `cuLaunchKernelEx` cluster-4
      execution, and increases 40-SM cluster-8 occupancy from 8 to 9 under
      `CU_DEV_SM_RESOURCE_SPLIT_MAX_POTENTIAL_CLUSTER_SIZE`). Load and replay the
      TP4 core from #807 with --lossless-kv-compression gpu. Also qualify
      structured partition placement on CUDA 13.1 and clustered cooperative replay
      with an effective preferred cluster dimension (attribute 11).

- [ ] Qualify GPU sleep and wake (`/v1/sleep`, `/v1/wake_up`, `flare orbit sleep`,
      `flare orbit wake`) for `Execution.async_transfers` cores on a multi-host
      RoCE cluster. Cross-host VMM remap/channel-start barrier, concurrent
      per-graph `TUNE`/`TUNED` replay with collective and async-transfer health
      polling, and runtime/controller admission support are in place across
      `helios/src/runtime_core/sleep.rs`, `helios/src/execution/{transport,parallel,ranks}.rs`,
      and `helios/src/server/{runtime,diffusion_runtime}.rs`. Close when verified
      end-to-end on physical multi-host RoCE hardware.

- [ ] Record the maintainer decision on pinned-revision payload trust for
      `ignition join --local-checkpoint [require|prefer]` (issue #126).
      Multi-host GPU qualification is complete on a two-host GB10 SM121
      ConnectX-7 pair (`Muse-Glimmer-1.5-30B-NVFP4`, 5 shards, cold OS page
      caches, warm kernel cache): compared against base `fabric-tcp` streaming
      (rank 0 `26.74 s`, rank 1 `15.93 s`, `0.00 GiB` local / `7.30 GiB` wire in
      `15.37 s` at `4.08 Gbit/s`, rank-1 peak `memfd` `8.00 MiB` / `RssShmem`
      `72.02 MiB` / pre-export system `Shmem` `50.45 MiB`), `--local-checkpoint
      require` (5/5 local shards) reduced rank-1 weight load to `6.67 s`
      (`2.39×` faster; rank 0 `19.62 s`, `7.30 GiB` local at `10.21 Gbit/s`,
      `0.00 GiB` wire, `0.00 MiB` `memfd`, `48.45 MiB` pre-export `Shmem`), and
      mixed-shard `--local-checkpoint prefer` (3/5 local shards, 2/5 remote)
      loaded rank 1 in `9.00 s` (`1.77×` faster; rank 0 `23.81 s`, `4.16 GiB`
      local at `4.32 Gbit/s` + `3.13 GiB` wire at `3.21 Gbit/s`, `8.00 MiB`
      `memfd`, `50.83 MiB` pre-export `Shmem`); missing-shard `require` failed
      fast in `3.60 s`. All `106/106` exported weight blobs matched by SHA-256
      across `base`, `require`, and `prefer`, and two-host `flare run` serving
      over dual-rail RoCE (`rocep1s0f0,roceP2p1s0f0`) produced exact
      `temperature=0.0` cross-core token agreement (`253` completion tokens,
      including `242` reasoning tokens) with clean `SIGTERM` shutdown. Close
      once the issue #126 trust decision is recorded.

- [ ] Implement serving routes for `VIDEO_RGB_U8`. Close when implemented,
      covered by scheduler/API and lifecycle tests, and the corresponding
      `designed, not implemented` marker in helios/model-contract.md is removed.

- [ ] Qualify zero-recapture VMM GPU sleep and wake (`/v1/sleep`, `/v1/wake_up`,
      `--sleep-on-idle`, and `--wake-on-request`) for pure-diffusion runtimes
      (`ServingRuntime::Diffusion`) against a full exported pure-diffusion core on
      Blackwell GPU hardware. `DiffusionRuntime` drain, `SleepController`
      coordination, idle sleep and coalesced wake-on-request wiring, CPU/HTTP
      lifecycle coverage, `live_cuda_vmm_pure_diffusion_runtime_sleep_wake_roundtrip`,
      `live_cuda_vmm_pure_diffusion_http_idle_sleep_and_wake_on_request_roundtrip`,
      and `docs/api.md` / `docs/cli-design.md` updates are in place.

- [ ] Qualify all-rank `OutputReadback` agreement (`rank_zero_only = false`) on
      real multi-GPU and multi-host deployments with an exported tensor-parallel
      core serving replicated diffusion outputs (synthetic captured-graph CUDA
      tests in `helios/src/execution/threaded/cuda_tests.rs` now qualify
      agreement and fail-closed divergence without frame publication across
      single-host 2-context `ThreadedExecutor`/`TensorParallelExecutor` and a
      two-host physical GB10 ConnectX-7 TCP deployment; full exported-core
      qualification remains open).

- [ ] Decide whether `OutputReadback` declares a shard layout so ranks that hold
      different bytes of one binding can be assembled into one output on
      multi-rank deployments. Assembly changes the captured-graph output
      contract and needs project-owner approval; until then such buffers must
      declare `rank_zero_only = true`, and differing bytes fail the frame. Close
      when the contract is approved and specified in helios/manifest.md, or
      rejected.

- [ ] Qualify remaining Gemma 4 vision configurations (`vision.patch_features = 768`
      alongside `ImageLayoutKind::Bracketed` and `ImagePreparationKind::AreaBudget`).
      Only 31B NVFP4 (FP8 KV) and 31B BF16 (BF16 KV) on SM120 TP1 have been
      qualified on the companion recipe stack; TP2/TP4, SM103/SM121, 26B-A4B,
      E2B/E4B (768-dim clipped-linear vision towers), and partial-span
      prefix-cache hits ending inside an atomic image envelope remain unverified.
      Close when the remaining hardware targets, model variants, and partial-span
      prefix-cache behavior are qualified or explicitly rejected.

- [ ] Decouple write-side spill profitability from CopyEngineGate wait for
      standalone DiskStore (--prefix-cache-memory 0), oversize CompositeStore
      records bypassing DRAM (DiskStore::inbound_rate), and PooledStore
      (tier="pool"). MemoryStore and DRAM-fitting CompositeStore records price
      NVMe spill profitability from Reply::active_elapsed (Refs #741), while
      DiskStore and PooledStore still price spills from end-to-end wall-clock
      rates. Close when standalone DiskStore, oversize CompositeStore records,
      and PooledStore track active transfer rates for write-side spill
      profitability while keeping online restore admission on wall-clock latency,
      with unit tests covering each tier.

- [ ] Measure same-stream programmatic dependent launch on an exported Inkling 2
      core: export with `triton.enable_pdl`, confirm the decode graphs carry
      programmatic edge annotations, compare token ids against the same model
      exported without the option, and record the nsys same-stream overlap. Close
      when the overlap is above the run-to-run noise and the token ids match.

- [ ] Complete remaining hardware NVDEC MP4 qualification with live `flare run`
      `/v1/chat/completions` `video_url` serving on an exported Qwen VL core
      declaring `image_tokens.video_feature_token` and `FrontendSettings.video`
      (`VideoInputSettings`). On physical GB10 (SM121, 20 ARM cores: 10×
      Cortex-X925 + 10× Cortex-A725, driver `580.196.07`, CUDA 13.2),
      `FLARE_RUN_CUDA_TESTS=1` test
      `frontend::images::video::tests::nvdec_probes_and_decodes_h264_mp4_on_gpu`
      passed (`1 passed` in `1.49 s` via `libnvcuvid.so.580.196.07`), and
      single-threaded release CPU `nv12_to_rgb8_with_lut` plus bicubic resize
      median/p95 frame latencies (`YuvLut::new` BT.709 limited setup `1.685 us`)
      measured `0.063/0.143 ms` (`256x192` no resize), `3.540/3.547 ms`
      (`640x360->448x252`: `0.299` + `3.241 ms`), `8.786/8.797 ms`
      (`1280x720->448x252`: `1.195` + `7.590 ms`), `11.462/11.488 ms`
      (`1280x720->672x392`: `1.195` + `10.267 ms`), `14.521/14.551 ms`
      (`1920x1080->448x252`: `2.685` + `11.835 ms`), `19.732/19.767 ms`
      (`1920x1080->672x392`: `2.688` + `17.043 ms`), and `53.681/54.131 ms`
      (`3840x2160->672x392`: `10.987` + `42.685 ms`), with bicubic resize
      accounting for 79–92% of per-frame CPU time on resized frames. Close when
      live Qwen VL `video_url` serving is verified on target hardware.

- [ ] Diagnose why batched `AsyncTransfer` H2D copies (`cuMemcpyBatchAsync_v2` in
      `helios/src/async_transfer/worker.rs`) hang on Windows, fix the underlying
      WDDM or registration hazard, and re-enable Windows batching once qualified
      on live Windows serving workloads without hangs. Close when Windows
      `AsyncTransfer` H2D batching is re-enabled and verified on Windows hardware.

- [ ] Complete remaining live multi-GPU qualification of same-host disaggregated
      prefill/decode serving (`docs/disaggregated-serving.md`): an 8-GPU SM120
      run (TP4 P + TP4 D over centralized UDS/SHM `flare selene`) verified
      `DeepSeek-V4.1-Flash-1214-8108c1f4-raw` (`gb202-tp4`, `--prefill-handoff-policy
      strict`, `flare_prefill_tokens_total == 0` on Decode, `fallback == 0`,
      `no-store` ephemeral consumption, vision PNG, WebSocket, Responses,
      Anthropic Messages, 4x 25,300-token prefill bursts at `12.72 ms` max decode
      ITL, and clean `SIGTERM` shutdown with `selene_pool_quarantined_bytes == 0`)
      prior to the Selene dispatcher hardening and rebase onto `8b41e5f59`.
      Still needed: heavy-load 8-GPU re-verification of the hardened dispatcher
      on the rebased build, colocated A/B greedy token-parity and ITL baseline
      measurements, live `ContinuationService` gRPC session checks, and TP1+TP1 /
      TP2+TP2 deployment checks. Close when those remaining live GPU checks are
      recorded.

- [ ] Extend disaggregated prefill/decode transport inside `selene/` and
      `selene-manager/` without expanding Helios's `PrefillService` contract:
      (1) cross-host RDMA on the `Put` leg (and multi-rank RDMA) so remote
      Prefill and Decode hosts share a centralized `flare selene` over RoCEv2, and
      (2) live multi-host GPU hardware qualification of multi-host `--rank`
      uncompressed `PutSource::Gpu` (implemented and CPU/loopback-tested across
      `selene/src/pool/{engine/writer.rs,agent.rs}` and `selene/src/offload.rs`
      for both shared-memory and data-channel pool links). Close when cross-host
      RDMA `Put` is implemented and multi-host `--rank` direct GPU puts are
      qualified on multi-host GPU hardware.

- [ ] Add multi-Decode (`M > 1`) front-end load balancing and Orbit
      disaggregated-group supervision (`designed, not implemented`) if
      deployments require scaling Decode horizontally alongside multiple Prefill
      groups. Close when multi-Decode routing and Orbit group supervision are
      implemented and tested.

- [ ] Qualify a CheckpointOverlay checkpoint on a second model recipe beyond the
      glm53 recipe in local-inference-lab/hyperflare-recipes (which declares
      brandonmusic/glm-5.3-flash-tr3-fp8 and
      brandonmusic/GLM-5.3-Flash-TrellisMX-2.375bpw-QEC) end to end through
      resolution, export, and `flare run` serving; remove when two distinct
      recipes have qualified overlay checkpoints.

- [ ] Qualify a recipe-declared unindexed multi-shard safetensors checkpoint
      through resolution, export, and `flare run` serving in
      local-inference-lab/hyperflare-recipes; remove when a recipe using
      `Recipe.shard_names` has qualified an unindexed multi-shard checkpoint end to
      end through resolution, export, and serving.

- [ ] Verify threaded-rank agreement/timing rejection after pop_completed_front
      and poison teardown through poll_ranks, rank_loop, and close in
      helios/src/execution/threaded.rs against real multi-GPU CUDA executors
      (beyond the bounded TLA+ models and CPU coordinator tests).

- [ ] Qualify threaded executor multi-GPU collective, failure-after-local-enqueue,
      and graph/cache/input-frame storage-lifetime protection on a real exported
      TP core via FLARE_THREADED_TEST_CORE in
      helios/src/execution/threaded/cuda_tests.rs (synthetic 4-GPU CUDA tests
      now cover pipelining, barrier/window backpressure, coordinate_step
      cancel, peer-validation failure, failure at local_submit after commit,
      in-flight drain, poison, and repeated checked teardown). See
      verification/helios-lifecycle/README.md#assumptions-and-limits.

- [ ] Confirm fixed external-address core loading with the native exporter under
      repeated `test_core_replays_without_python` + `exec_handover` runs
      (`helios/src/runtime_core/va_guard.rs` now places best-effort exterior
      one-page `PROT_NONE` bookends before `cuInit(0)` on Linux to block
      contiguous `mmap(NULL, L)` placements larger than each `< 8.0625 GiB`
      merged interval without mapping the recorded interiors; qualified live on
      SM120 / CUDA 13.2 across `fixed_core_fixture.py` legacy/payload + 5x
      `exec_handover` + 25x fresh-process replays).

- [ ] Qualify RoCE ring and chain transport beyond GLM-5.3 Flash / Qwen3.8-Flash
      TP4 (CPU proxy) and Qwen3.8-27B / DeepSeek-V4.1 TP4 (hardware hairpin) on
      four DGX Sparks, and Qwen4-35B-A3B-NVFP4 TP2 (`--roce-ring` and `--roce-chain`,
      default hardware hairpin and `--roce-proxy`, zero intermediate transit hops)
      on two DGX Sparks: other recipes, TP3, and 3+/4-node `--roce-chain` on hosts
      cabled as a chain with intermediate transit hops. Close each when
      preparation, export, native serving, signed-core verification, and
      coordinated shutdown complete on that configuration. See
      multi-host.md#roce-ring-and-chain-transport.

- [ ] Qualify the selene test suite on Windows ARM64 (cargo test --locked
      --release --manifest-path selene/Cargo.toml) and investigate the cache
      read-ahead test stalls on ARM64; Windows x86_64 selene passes in
      .github/workflows/rust-cpu.yml under --test-threads=1. See windows.md.

- [ ] Run the Helios release tests on Windows ARM64 (cargo test --locked
      --release --manifest-path helios/Cargo.toml --features runtime-core,server)
      to qualify the full test suite on an ARM64 Windows host; Windows x86_64
      Helios passes in .github/workflows/rust-cpu.yml.

- [ ] Add a parser-start test in helios/tests/parser_start.rs for Muse Spark,
      whose Jinja prompt skips a marker spelled by request text, with the gated
      checkpoint tokenizer and prepared chat template; Muse Spark remains
      inaccessible in this test environment. Close when Muse Spark has a
      generation-prompt case and a continued-message case.

- [ ] Run helios/tests/ordinary_tokens.rs against the gated Muse Spark tokenizer
      and read its pre-tokenizer for prefix-prepending Metaspace (see the test
      header). Close when Muse Spark passes and does not use prefix-prepending
      Metaspace, or loading rejects it.
- [ ] Confirm the export-only checks of upstream `#1252` on the first Glimmer-family export at
      this base; the CPU move gate runs no export, so each is unproven here.
      - The 44-bit ceiling applies only to retained allocations marked `preserve_address`
        (`heliopause/src/export/capture.rs:1942`, set at `ignition/preparation/runtime_core.py:517-527`);
        an unmarked retained allocation exports unchecked.
      - `persistent_empty` falls back to a plain `torch.empty_strided` outside a core-storage
        context (`ignition/preparation/persistent.py:208`) — the path the recipes fork's
        `pack_body_nvfp4` takes (`hyperflare_recipes/components/weights.py:1061`).
      - `record_numeric_tensor` no-ops without a `NumericStorage` context
        (`ignition/preparation/tensor_metadata.py:113`), classifying declared bytes opaque
        instead of raising; the unbounded-interval catalog bails at a 65,536 span
        (`ignition/preparation/tensor_metadata.py:66`), so every fork NVFP4 tensor must appear
        in the declared views.
      - The fork's `Windowed` layout must pass the `device_window` threading; a construction
        omitting it falls back to the default window (`heliopause/src/allocator.rs:63-68`).
      - Muse Glimmer 1.5 (`muse_glimmer_1_5_nvfp4`) declares `@weight_container` on
        `LayerWeights`, `ModelWeights`, and `VisionWeights`, records numeric metadata on
        dequantized embeddings and quantized projection biases, and allocates vision scratch
        through pooled `buffers` (`hyperflare_recipes/recipes/muse_glimmer_1_5_nvfp4/vision.py`).
      Remove when the operator's Muse Glimmer 1.5 export exercises these checks on this base.

- [ ] Consolidate `/proc/driver/nvidia/params` PCIe Relaxed Ordering parsing
      between `helios/src/cuda.rs` and `flare-cli/src/doctor.rs` into one shared
      parser after `#1215` and `#1436` land, and qualify the discrete-Linux
      `RO=1` D2H tail fences in `helios/src/offload/transfer.rs`,
      `helios/src/offload/transfer/gpu_codec.rs`,
      `helios/src/runtime_core/sleep.rs`, `helios/src/execution/kv_migration.rs`,
      and `helios/src/async_transfer/worker.rs` (`Opcode::DevToHost`) on discrete
      Linux hardware with `EnablePCIERelaxedOrderingMode=1`. Close when the
      params parser lives in a single shared module and those discrete-Linux
      `RO=1` paths are hardware-qualified.

- [ ] Qualify export-time fat-cubin linking (`docs/core-format-design.md`) across
      full-model SM120 TP1 export and `flare run` serving under CAPMERC parity
      validation and graph-set bucketing, multi-rank exports, SM103 exports,
      SM121 export with `libnvJitLink` 13.5+ (checking whether the `sm_121a`
      Triton buckets that fell back under 13.4 link cleanly), and Windows
      `libnvJitLink` discovery. Qualified so far: SM120 CAPMERC linker and
      device-execution parity tests with `libnvJitLink` 13.5.79 (plus an earlier
      gemma-4-e2b SM120 TP1 export that predated CAPMERC validation and
      graph-set bucketing), SM121 (GB10) CAPMERC linker and device-execution
      parity tests with `libnvJitLink` 13.0.88 (zero-SMEM fat-cubin execution
      plus `< 13.5` reserved-SMEM fallback), and full-model SM121 TP1 export and
      live `flare run` serving on GB10 (`Muse-Glimmer-1.5-30B-NVFP4` with DFlash2
      `mtp-draft-tokens=7`, driver `580.196.07`, `libnvJitLink` 13.4), which
      linked `336` of `480` eligible stateless modules into `43` fat cubins (`71`
      unpaired standalone; `73` in `23` `sm_121a` Triton buckets fell back
      cleanly to standalone after CAPMERC static shared-memory / `.nv.info`
      parity rejection or `nvJitLinkAddData` failure), passed `flare inspect`,
      loaded all `2,118` kernels across `36` graphs in `0.2 s`, served
      deterministic greedy `/v1/chat/completions` (`403` completion tokens
      exact match on content and reasoning_content across cached repeat, `177`
      speculative rounds), and exited cleanly on `SIGTERM`. Close when each
      remaining configuration exports a core whose fat cubins load and serve
      through `flare run`, or when the configuration is excluded from linking.
