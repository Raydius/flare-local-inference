# Unrun CPU-Suite Checks and Gates

Recorded from the branch CPU test runs on `pr/muse-glimmer-nvfp4` (`recipes`, base `18c9055e` with Ignition installed from `core`) and `pr/muse-glimmer` (`core`, base `0a8c20f44`). Each scope ran under the 14 GiB RSS watchdog without GPU assignment (`FLARE_RUN_CUDA_TESTS` unset).

## Summary

| Repository | Base passed / failed | Branch passed / failed | Branch-only failures (`comm -13`) | Skipped / ignored on branch |
| --- | --- | --- | --- | --- |
| `hyperflare-recipes` (`pytest`) | 730 / 23 | 819 / 23 | 0 | 29 |
| `flare-local-inference` (`pytest` + `cargo test -p flare-helios`) | 2932 / 75 | 2945 / 75 | 0 | 157 (74 Python, 83 Rust) |

Note: On this host `ulimit -Hl` caps locked memory (`RLIMIT_MEMLOCK`) at 8192 KiB instead of the 64 MiB configured in CI, which produces identical `Cannot allocate memory (os error 12)` failures in `engram` `io_uring` and `core_protection`/`export_transfer` locked-memory tests on both base and branch.

In addition, `helios/src/frontend/images/muse_glimmer.rs::tests::native_pixels_match_canonical_transformers_processor` returned early during the bare `core` worktree `cargo test` run because `../.venv/bin/python` was absent; rerunning that test with `core/.venv` pointed at `venv-branch` executed `MuseGlimmerImageProcessor` and passed in 2.50s.

## `hyperflare-recipes` (`pr/muse-glimmer-nvfp4`) — 29 skipped tests

| Test ID | Gate / Skip Reason |
| --- | --- |
| `tests.frontend.test_muse_glimmer::test_native_muse_glimmer_chat_matches_checkpoint` | requires pinned Muse Glimmer checkpoint frontend assets |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[deepseek41]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[deepseek4]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[gemma4]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[glm53]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[inkling2]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[inkling2_mini]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[kimi31]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[kimi3]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[mimo_v2]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[minimax_m3]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[muse_spark]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[nemotron_h]` | checkpoint structural metadata is not cached |
| `tests.preparation.test_frontend_metadata::test_cached_checkpoint_structural_metadata_extracts_without_model_weights[step5]` | checkpoint structural metadata is not cached |
| `tests.recipes.muse_glimmer_nvfp4.test_attention_cuda::test_decode_wrap_and_inactive_lanes[-1]` | requires assigned CUDA GPU |
| `tests.recipes.muse_glimmer_nvfp4.test_attention_cuda::test_decode_wrap_and_inactive_lanes[2048]` | requires assigned CUDA GPU |
| `tests.recipes.muse_glimmer_nvfp4.test_attention_cuda::test_sliding_prefill_gates_the_raw_attended_value` | requires assigned CUDA GPU |
| `tests.recipes.muse_glimmer_nvfp4.test_config::test_pinned_checkpoint_matches_the_fixture_and_declared_stored_bytes` | FLARE_MUSE_GLIMMER_SNAPSHOT names no checkpoint |
| `tests.recipes.muse_glimmer_nvfp4.test_dflash_cuda::test_width_16_round_proposes_the_dflash2_block` | FLARE_MUSE_GLIMMER_DFLASH2 names no DFlash2 checkpoint |
| `tests.recipes.muse_glimmer_nvfp4.test_draft_weights::test_dflash2_load_reads_the_projection_convolutions_and_selector` | requires assigned CUDA_VISIBLE_DEVICES |
| `tests.recipes.muse_glimmer_nvfp4.test_reference_cuda::test_prepared_prefill_and_decode_match_the_reference_across_the_window` | FLARE_MUSE_GLIMMER_SNAPSHOT names no checkpoint |
| `tests.recipes.muse_glimmer_nvfp4.test_vision_cuda::test_checkpoint_parity_on_evaluation_images` | FLARE_MUSE_GLIMMER_SNAPSHOT names no checkpoint |
| `tests.recipes.muse_glimmer_nvfp4.test_vision_cuda::test_synthetic_parity_on_random_weights[1024-grid0]` | requires explicit GPU assignment and FLARE_RUN_CUDA_TESTS=1 |
| `tests.recipes.muse_glimmer_nvfp4.test_vision_cuda::test_synthetic_parity_on_random_weights[4096-grid1]` | requires explicit GPU assignment and FLARE_RUN_CUDA_TESTS=1 |
| `tests.recipes.test_gemma4::test_canonical_chat_templates_match_pinned_google_sources[gemma-4-12b]` | Google checkpoint configuration and chat template are not cached |
| `tests.recipes.test_gemma4::test_canonical_chat_templates_match_pinned_google_sources[gemma-4-26b-a4b]` | Google checkpoint configuration and chat template are not cached |
| `tests.recipes.test_gemma4::test_canonical_chat_templates_match_pinned_google_sources[gemma-4-31b]` | Google checkpoint configuration and chat template are not cached |
| `tests.recipes.test_gemma4::test_canonical_chat_templates_match_pinned_google_sources[gemma-4-e2b]` | Google checkpoint configuration and chat template are not cached |
| `tests.recipes.test_gemma4::test_canonical_chat_templates_match_pinned_google_sources[gemma-4-e4b]` | Google checkpoint configuration and chat template are not cached |

## `flare-local-inference` (`pr/muse-glimmer`) Python — 74 skipped tests

| Test ID | Gate / Skip Reason |
| --- | --- |
| `tests.preparation.test_capture_cublas_workspace_cuda::test_first_capture_binds_workspace_from_the_recording_pool` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_capture_order_cuda::test_capture_pool_reuses_larger_compiled_request_on_fresh_and_cached_load` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_capture_order_cuda::test_compiled_warmup_orders_largest_allocation_first_under_retention` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_core_snapshot::test_payload_cache_convert_combine_and_promote` | payload fixture generation requires explicit CUDA test opt-in |
| `tests.preparation.test_core_snapshot::test_payload_sign_uses_external_source_profile_namespace` | requires an actual payload core and its source publisher profile |
| `tests.preparation.test_core_storage::test_windows_host_range_stays_below_stalling_wddm_addresses` | Windows WDDM address layout |
| `tests.preparation.test_export_progress::test_native_export_terminal_progress[0]` | requires a POSIX PTY and explicit CUDA test opt-in |
| `tests.preparation.test_export_progress::test_native_export_terminal_progress[1]` | requires a POSIX PTY and explicit CUDA test opt-in |
| `tests.preparation.test_gelu_storage::test_compiled_gelu_reuses_storage_after_opaque_consumer[cuda]` | requires CUDA test opt-in |
| `tests.preparation.test_graph_local_scratch_cuda::test_graph_local_prepared_scratch_survives_alternating_capture_variants[False]` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_graph_local_scratch_cuda::test_graph_local_prepared_scratch_survives_alternating_capture_variants[True]` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_graph_local_scratch_cuda::test_storage_backend_reuses_graph_local_prepared_outputs_and_workspace` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_inductor_tuning_cuda::test_clock_lock_covers_only_actual_inductor_trials` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_cooperative_vision_validation_freezes_and_restores[single]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_cooperative_vision_validation_freezes_and_restores[tp2]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_distributed_catalog_reconciles_real_conflicting_candidates[False]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_distributed_catalog_reconciles_real_conflicting_candidates[True]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_frozen_restore_ignores_conflicting_enabled_local_cache` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_input_reset_survives_tuning_and_frozen_warmup[single-False]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_input_reset_survives_tuning_and_frozen_warmup[single-True]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_input_reset_survives_tuning_and_frozen_warmup[tp2-False]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_input_reset_survives_tuning_and_frozen_warmup[tp2-True]` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_long_generated_kernel_names_freeze_and_restore` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_single_rank_default_tuning_is_frozen_on_reload` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_tuning_cuda::test_unreferenced_bundled_candidates_are_dropped_and_named_kernels_still_bind` | requires explicitly assigned CUDA devices |
| `tests.preparation.test_inductor_workspace_lifetimes_cuda::test_combined_pool_cooperative_validation_replays_without_workspace_aliasing` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_memory_inventory::test_cuda_inventory_tracks_shared_scratch_and_bounded_cache` | requires an assigned CUDA device |
| `tests.preparation.test_memory_inventory::test_overlapping_views_bound_claims_and_preserve_first_owner` | requires an assigned CUDA device |
| `tests.preparation.test_memory_inventory::test_repeated_strided_views_have_one_owner_and_preserve_holes` | requires an assigned CUDA device |
| `tests.preparation.test_module_images::test_native_recorder_tracks_real_driver_allocation_and_context_lifetimes` | requires explicit CUDA test opt-in |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_raw_bits_and_transposed_storage[dtype0]` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_raw_bits_and_transposed_storage[dtype1]` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_raw_bits_and_transposed_storage[dtype2]` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_raw_bits_and_transposed_storage[dtype3]` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_raw_bits_and_transposed_storage[dtype4]` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_raw_bits_and_transposed_storage[dtype5]` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_raw_bits_and_transposed_storage[dtype6]` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_packing_preserves_recorded_checkpoint_sources` | requires an assigned CUDA GPU |
| `tests.preparation.test_packed_weights_cuda::test_weight_tree_identity_and_dense_layout_validation` | requires an assigned CUDA GPU |
| `tests.preparation.test_peer_storage_cuda::test_fixed_and_dynamic_peer_mappings` | requires two assigned CUDA devices and FLARE_RUN_TP_CUDA_TESTS=1 |
| `tests.preparation.test_prompt_catalog::test_flag_off_export_preserves_ordinary_catalog_and_buffers` | requires matching flag-off and flag-on exports |
| `tests.preparation.test_recorded_export_graph_cuda::test_export_capture_retains_cuda_handles_and_preserves_storage` | requires explicit CUDA test opt-in |
| `tests.preparation.test_recorded_export_graph_cuda::test_exported_node_priority_core_loads_and_replays_in_helios` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_captured_shared_memory_exceeds_function_allowance` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_captured_weight_payloads_survive_relocation_and_capacity_changes` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_cooperative_core_clamps_to_device_capacity` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_core_replays_without_python[67108864-fixed_core_fixture.py-test_fixed_runtime_core-native fixed-address replay passed-False]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_core_replays_without_python[67108864-fixed_core_fixture.py-test_fixed_runtime_core-native fixed-address replay passed-True]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_core_replays_without_python[67108864-runtime_core_fixture.py-test_runtime_core-192 graph launches-False]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_core_replays_without_python[68719476736-fixed_core_fixture.py-test_fixed_runtime_core-native fixed-address replay passed-False]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_core_replays_without_python[68719476736-fixed_core_fixture.py-test_fixed_runtime_core-native fixed-address replay passed-True]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_core_replays_without_python[68719476736-runtime_core_fixture.py-test_runtime_core-192 graph launches-False]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_native_graph_export_preserves_construction_order_across_branches` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_payload_forms_preserve_signatures_and_replay[fixed_core_fixture.py-test_fixed_runtime_core-native fixed-address replay passed-False]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_payload_forms_preserve_signatures_and_replay[runtime_core_fixture.py-test_runtime_core-192 graph launches-False]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_payload_forms_preserve_signatures_and_replay[runtime_core_fixture.py-test_runtime_core-192 graph launches-True]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_core::test_payload_forms_preserve_signatures_and_replay[runtime_core_fixture.py-test_runtime_core-192 graph launches-template]` | requires explicit CUDA test opt-in |
| `tests.preparation.test_runtime_dynamo::test_real_dynamo_trace_accepts_event_before_mutation[False]` | CUDA stream tracing requires explicitly assigned devices |
| `tests.preparation.test_runtime_dynamo::test_real_dynamo_trace_accepts_event_before_mutation[True]` | CUDA stream tracing requires explicitly assigned devices |
| `tests.preparation.test_runtime_dynamo::test_real_dynamo_trace_accepts_event_on_unmutated_stream` | CUDA stream tracing requires explicitly assigned devices |
| `tests.preparation.test_runtime_dynamo::test_real_dynamo_trace_keeps_checks_after_an_earlier_event` | CUDA stream tracing requires explicitly assigned devices |
| `tests.preparation.test_runtime_dynamo::test_real_dynamo_trace_restarts_and_rejects_event_after_mutation[False]` | CUDA stream tracing requires explicitly assigned devices |
| `tests.preparation.test_runtime_dynamo::test_real_dynamo_trace_restarts_and_rejects_event_after_mutation[True]` | CUDA stream tracing requires explicitly assigned devices |
| `tests.preparation.test_runtime_dynamo::test_real_dynamo_trace_without_events_never_scans_inputs` | CUDA stream tracing requires explicitly assigned devices |
| `tests.preparation.test_scratch_cuda::test_auxiliary_stream_remains_independent_after_pool_wraparound` | explicit CUDA assignment required |
| `tests.preparation.test_scratch_cuda::test_partitioned_scratch_rebinds_and_alternates_with_whole_buffer_graph` | explicit CUDA assignment required |
| `tests.preparation.test_storage_lifetimes_cuda::test_compiled_copy_does_not_defer_past_mutated_temporary` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_storage_lifetimes_cuda::test_compiled_multi_output_fresh_ops_preserve_pre_mutation_values` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_storage_lifetimes_cuda::test_compiled_multi_output_views_preserve_pre_mutation_values[chunk]` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_storage_lifetimes_cuda::test_compiled_multi_output_views_preserve_pre_mutation_values[split]` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_storage_lifetimes_cuda::test_compiled_multi_output_views_preserve_pre_mutation_values[unbind]` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_storage_lifetimes_cuda::test_compiled_split_view_of_mutable_storage_observes_mutation` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_unavailable_resources::test_collective_transport_metadata_leaves_cuda_resources_on_the_owning_rank` | requires an explicitly assigned CUDA device |
| `tests.preparation.test_virtual_storage_cuda::test_virtual_pages_grow_in_place_after_compilation` | requires an explicitly assigned CUDA device |

## `flare-local-inference` (`pr/muse-glimmer`) Rust `helios` — 83 ignored tests

| Test ID | Gate / Ignore Reason |
| --- | --- |
| `helios::src/lib.rs::core::export::cache_tests::verify_actual_tp16_cached_payloads` | requires a validated TP16 cache entry and exclusive authorization for payload I/O |
| `helios::src/lib.rs::cuda::tests::batched_copies_round_trip_through_registered_memory` | requires a CUDA device; FLARE_OFFLOAD_TEST_DIR names a directory supporting direct I/O |
| `helios::src/lib.rs::cuda::tests::host_registration_unregisters_when_dropped_on_another_thread` | requires CUDA device 0 |
| `helios::src/lib.rs::cuda::tests::pinned_host_event_and_stream_release_when_dropped_on_another_thread` | requires CUDA device 0 |
| `helios::src/lib.rs::execution::threaded::cuda_tests::four_cuda_rank_threads_preserve_two_frames_and_device_continuations` | requires four assigned CUDA devices and FLARE_THREADED_TEST_CORE |
| `helios::src/lib.rs::execution::transport::confidence_tests::mapped_and_device_confidence_survive_repeated_graph_replay` | requires a CUDA device selected through CUDA_VISIBLE_DEVICES |
| `helios::src/lib.rs::grammar::recipient_tests::recipient_headers_constrain_checkpoint_answers_and_tool_recipients` | requires FLARE_MUSE_SPARK_SNAPSHOT checkpoint tokenizer |
| `helios::src/lib.rs::grammar::strict::tests::ds41_checkpoint_strict_dsml_fixture_replays_complete_masks` | requires FLARE_DEEPSEEK_TEST_SNAPSHOT pointing to DeepSeek-V4.1-Flash-1017 |
| `helios::src/lib.rs::grammar::tests::checkpoint_mask_trace` | requires FLARE_CHECKPOINT pointing to the exact Qwen3.8 checkpoint |
| `helios::src/lib.rs::grammar::tests::qwen_output_envelope_uses_checkpoint_token_bytes` | requires FLARE_TEST_SNAPSHOT with the Qwen tokenizer |
| `helios::src/lib.rs::offload::gpu_tests::composite::composite_round_trips_through_memory_and_disk_on_a_loaded_core` | requires FLARE_OFFLOAD_TEST_CORE naming an exported core and a free GPU 0 |
| `helios::src/lib.rs::offload::gpu_tests::composite::composite_writes_a_child_published_while_its_parent_is_in_flight` | requires FLARE_OFFLOAD_TEST_CORE naming an exported core and a free GPU 0 |
| `helios::src/lib.rs::offload::gpu_tests::disk_store::staged_store_round_trips_records_through_files_and_a_restart` | requires FLARE_OFFLOAD_TEST_CORE naming an exported core and a free GPU 0 |
| `helios::src/lib.rs::offload::gpu_tests::geometry::core_geometry_lists_every_plane` | requires FLARE_OFFLOAD_TEST_CORE naming an exported core and a free GPU 0 |
| `helios::src/lib.rs::offload::gpu_tests::memory::memory_store_round_trips_a_checkpoint_through_a_loaded_core` | requires FLARE_OFFLOAD_TEST_CORE naming an exported core and a free GPU 0 |
| `helios::src/lib.rs::offload::gpu_tests::memory::memory_store_round_trips_a_multi_window_checkpoint` | requires FLARE_OFFLOAD_TEST_CORE naming an exported core and a free GPU 0 |
| `helios::src/lib.rs::offload::transfer::codec::tests::cpu_vram_capture_and_restore_copies_exact_bytes_and_rejects_corruption` | exercises CPU VRAM <-> DRAM capture and restore onto a GPU |
| `helios::src/lib.rs::offload::transfer::codec::tests::gpu_vram_capture_and_restore_copies_exact_bytes_and_rejects_corruption` | exercises GPU GKV1 VRAM <-> DRAM capture and restore onto a GPU |
| `helios::src/lib.rs::offload::transfer::codec::tests::mixed_cpu_and_gpu_modes_restore_each_others_packets_and_write_their_own` | exercises mixed CPU ZKV1 <-> GPU GKV1 cross-mode restore without abandoning cache |
| `helios::src/lib.rs::offload::transfer::gpu_codec::imp::tests::gpu_codec_latent576_24_layer_roundtrip_and_compression_vs_bytes` | exercises pure-CUDA GPU KV codec on real CUDA GPU |
| `helios::src/lib.rs::offload::transfer::gpu_codec::imp::tests::gpu_codec_round_trips_all_encodings_and_rejects_corruption` | exercises pure-CUDA GPU KV codec on real CUDA GPU |
| `helios::src/lib.rs::offload::transfer::tests::split_pools_cost_each_device_its_part_and_round_trip_units` | requires two CUDA devices |
| `helios::src/lib.rs::offload::transfer::tests::transfers_round_trip_pages_and_a_row_through_a_loaded_core` | requires FLARE_OFFLOAD_TEST_CORE naming an exported core and a free GPU 0 |
| `helios::src/lib.rs::runtime_core::cache_memory::tests::cuda_aliases_preserve_rows_while_unowned_pages_are_rewritten` | requires an assigned CUDA_VISIBLE_DEVICES GPU |
| `helios::src/lib.rs::runtime_core::cooperative_tests::oversized_cooperative_grids_replay_at_device_capacity` | requires FLARE_COOPERATIVE_TEST_CORE exported by cooperative_core_fixture.py on the assigned GPU |
| `helios::src/lib.rs::runtime_core::event_tests::disk_cached_and_resident_tables_feed_native_b12x_graphs` | requires FLARE_ENGRAM_TEST_CORE exported by engram_core_fixture.py on the assigned GPU |
| `helios::src/lib.rs::runtime_core::event_tests::named_external_wait_survives_export_and_native_replay` | requires FLARE_EVENT_TEST_CORE exported by fixed_core_fixture.py on the assigned GPU |
| `helios::src/lib.rs::runtime_core::memory::tests::cuda_memory_limits_account_for_context_and_allocations` | requires an assigned CUDA_VISIBLE_DEVICES GPU |
| `helios::src/lib.rs::runtime_core::node_priority_tests::exported_node_priority_core_instantiates_and_replays_in_helios` | requires FLARE_NODE_PRIORITY_TEST_CORE exported by node_priority_core_fixture.py on the assigned GPU |
| `helios::src/lib.rs::runtime_core::persistent_worker::tests::cuda_graph_executor_starts_worker_after_startup_tuning_and_drains_on_close` | requires an assigned CUDA_VISIBLE_DEVICES GPU supporting Green Contexts |
| `helios::src/lib.rs::runtime_core::persistent_worker::tests::cuda_green_context_persistent_worker_runs_concurrently_with_cooperative_compute_and_drains_cleanly` | requires an assigned CUDA_VISIBLE_DEVICES GPU supporting Green Contexts |
| `helios::src/lib.rs::runtime_core::persistent_worker::tests::cuda_persistent_worker_drain_timeout_transitions_to_failed_drain` | requires an assigned CUDA_VISIBLE_DEVICES GPU supporting Green Contexts |
| `helios::src/lib.rs::runtime_core::programmatic_edge_tests::native_core_preserves_programmatic_overlap` | requires FLARE_PROGRAMMATIC_EDGE_TEST_CORE exported on the assigned GPU |
| `helios::src/lib.rs::runtime_core::shared_memory_tests::captured_shared_memory_exceeding_function_allowance_replays` | requires FLARE_SHARED_MEMORY_TEST_CORE exported by shared_memory_core_fixture.py on the assigned GPU |
| `helios::src/lib.rs::scheduler::cache_memory::tests::production_geometry_quote_matches_reference` | reference search takes seconds at production geometry |
| `helios::src/lib.rs::scheduler::cache_memory::tests::snapshot_quote_cost_at_production_geometry` | measures cost; run explicitly in release |
| `helios::src/lib.rs::scheduler::policy_tests::mixed_tail_planning_cpu_measurement` | manual CPU scheduler planning measurement |
| `helios::src/lib.rs::scheduler::policy_tests::planning_tests::benchmark_packed_planning` | CPU planning benchmark; run in release mode with --ignored --nocapture --test-threads=1 |
| `helios::src/lib.rs::server::request::recipient_tests::recipient_request_preparation_preserves_protocols_tools_and_continuation` | requires FLARE_MUSE_SPARK_SNAPSHOT checkpoint tokenizer |
| `helios::src/lib.rs::server::request::tml_tests::images_preserve_reference_order_feature_spans_and_message_endpoints` | requires FLARE_INKLING2_TEST_SNAPSHOT with the Inkling 2 tokenizer |
| `helios::src/lib.rs::server::request::tml_tests::message_endpoints_are_prefixes_of_longer_conversations` | requires FLARE_INKLING2_TEST_SNAPSHOT with the Inkling 2 tokenizer |
| `helios::src/lib.rs::server::request::tml_tests::outputs_match_reference_parses` | requires FLARE_INKLING2_TEST_SNAPSHOT with the Inkling 2 tokenizer |
| `helios::src/lib.rs::server::request::tml_tests::prompts_match_tml_renderers_token_for_token` | requires FLARE_INKLING2_TEST_SNAPSHOT with the Inkling 2 tokenizer |
| `helios::src/lib.rs::server::request::tml_tests::structured_output_grammars_constrain_frames` | requires FLARE_INKLING2_TEST_SNAPSHOT with the Inkling 2 tokenizer |
| `helios::src/lib.rs::server::request::tml_tests::thinking_budget_prepares_content_headers_cut` | requires FLARE_INKLING2_TEST_SNAPSHOT with the Inkling 2 tokenizer |
| `helios::src/lib.rs::server::runtime::prompt_tests::prompt_prefill_gpu_and_native_costs` | requires CUDA and FLARE_PROMPT_TEST_CORE plus FLARE_PROMPT_TEST_PUBLISHERS |
| `helios::tests/actual_qwen38_tp2.rs::actual_qwen38_tp2_local_acquisition_matches_independent_export` | requires FLARE_QWEN38_TP_QUALIFICATION with signed TP1/TP2 and an externally combined core |
| `helios::tests/actual_w4a16.rs::actual_w4a16_combine_preserves_all_initializers_and_globals` | requires FLARE_ACTUAL_W4A16_FIXTURE with signed TP1/TP2 actual W4A16 cores |
| `helios::tests/deepseek_encoder.rs::checkpoint_tokenizer_preserves_canonical_image_order_and_prefixes` | requires FLARE_DEEPSEEK_TEST_SNAPSHOT pointing to a DeepSeek tokenizer |
| `helios::tests/deepseek_frontend.rs::numeric_effort_matches_python_reference_bytes_and_checkpoint_token_ids` | requires FLARE_DEEPSEEK_TEST_SNAPSHOT pointing to DeepSeek-V4.1-Flash-1017 |
| `helios::tests/deepseek_frontend.rs::official_encoder_renders_and_initializes_native_output_state` | requires FLARE_DEEPSEEK_TEST_SNAPSHOT pointing to the DeepSeek checkpoint |
| `helios::tests/glm_frontend.rs::checkpoint_template_tokenization_requests_and_message_boundaries_match_transformers` | requires FLARE_GLM_TEST_SNAPSHOT and FLARE_GLM_FRONTEND_REFERENCE from generate_glm_fixtures.py |
| `helios::tests/image_admission.rs::jpeg_and_oriented_png_use_actual_checkpoint_request_preparation` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/image_admission.rs::nemotron_text_spelling_the_image_placeholder_positions_an_attached_image` | requires FLARE_NEMOTRON_TEST_SNAPSHOT with the Nemotron-3.5 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/instruction_boundary.rs::complete_user_and_empty_system_messages_have_checkpoints` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/instruction_boundary.rs::completed_prompt_and_invalid_messages_do_not_produce_reusable_final_cuts` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/instruction_boundary.rs::exact_short_instruction_boundary_survives_changed_user_content` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/instruction_boundary.rs::inline_system_messages_render_in_place_without_changing_the_prefix` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/instruction_boundary.rs::omitted_output_limit_fills_context_after_chat_tokenization` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/instruction_boundary.rs::reasoning_defaults_and_explicit_overrides_follow_actual_system_rendering` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/instruction_boundary.rs::tool_and_system_prefix_survives_assistant_continuation` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/instruction_boundary.rs::tool_instructions_are_rendered_without_explicit_system_and_disable_with_none` | requires FLARE_TEST_SNAPSHOT pointing to the pinned Qwen checkpoint |
| `helios::tests/ordinary_tokens.rs::deepseek_ordinary_tokens` | requires FLARE_DEEPSEEK_TEST_SNAPSHOT with the DeepSeek V4.1 tokenizer |
| `helios::tests/ordinary_tokens.rs::gemma4_ordinary_tokens` | requires FLARE_GEMMA4_TEST_SNAPSHOT with the Gemma 4 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/ordinary_tokens.rs::glm53_ordinary_tokens` | requires FLARE_GLM_TEST_SNAPSHOT with the GLM-5.3 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/ordinary_tokens.rs::mimo_ordinary_tokens` | requires FLARE_MIMO_TEST_SNAPSHOT with the MiMo-V2.6 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/ordinary_tokens.rs::nemotron_ordinary_tokens` | requires FLARE_NEMOTRON_TEST_SNAPSHOT with the Nemotron-3.5 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/ordinary_tokens.rs::qwen38_ordinary_tokens` | requires FLARE_TEST_SNAPSHOT with the Qwen3.8 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/ordinary_tokens.rs::step5_ordinary_tokens` | requires FLARE_STEP5_TEST_SNAPSHOT with the Step-5 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/parser_start.rs::glm53_parser_start` | requires FLARE_GLM_TEST_SNAPSHOT with the GLM-5.3 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/parser_start.rs::mimo_v2_parser_start` | requires FLARE_MIMO_TEST_SNAPSHOT with the MiMo-V2 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/parser_start.rs::nemotron_h_parser_start` | requires FLARE_NEMOTRON_TEST_SNAPSHOT with the Nemotron-3.5 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/parser_start.rs::qwen38_parser_start` | requires FLARE_TEST_SNAPSHOT with the Qwen3.8 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/parser_start.rs::step5_parser_start` | requires FLARE_STEP5_TEST_SNAPSHOT with the Step-5 tokenizer and FLARE_TEST_TEMPLATE_DIR |
| `helios::tests/reasoning_delimiters.rs::deepseek41_dsml_reasoning_uses_special_tokens` | requires FLARE_DEEPSEEK_TEST_SNAPSHOT pointing to the DeepSeek checkpoint |
| `helios::tests/reasoning_delimiters.rs::gemma4_channel_close_is_a_single_token` | requires FLARE_GEMMA4_TEST_SNAPSHOT with the Gemma 4 tokenizer |
| `helios::tests/reasoning_delimiters.rs::glm53_close_delimiter_tokens_never_become_content` | requires FLARE_GLM_TEST_SNAPSHOT with the GLM-5.3 tokenizer |
| `helios::tests/reasoning_delimiters.rs::glm53_think_tags_are_single_tokens` | requires FLARE_GLM_TEST_SNAPSHOT with the GLM-5.3 tokenizer |
| `helios::tests/reasoning_delimiters.rs::mimo_v2_think_tags_are_single_tokens` | requires FLARE_MIMO_TEST_SNAPSHOT with the MiMo-V2 tokenizer |
| `helios::tests/reasoning_delimiters.rs::minimax_m3_think_tags_are_single_tokens` | requires FLARE_MINIMAX_TEST_SNAPSHOT with the MiniMax M3 tokenizer |
| `helios::tests/reasoning_delimiters.rs::nemotron_h_think_tags_are_single_tokens` | requires FLARE_NEMOTRON_TEST_SNAPSHOT with the Nemotron-3.5 tokenizer |
| `helios::tests/reasoning_delimiters.rs::qwen38_think_tags_are_single_tokens` | requires FLARE_TEST_SNAPSHOT with the Qwen3.8 tokenizer |
| `helios::tests/reasoning_delimiters.rs::step5_think_tags_are_single_tokens` | requires FLARE_STEP5_TEST_SNAPSHOT with the Step-5 tokenizer |
