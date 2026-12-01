# Call b12x short_conv kernel getter in GDN recovery

Tier: 2
Type: bug
Mode: hotfix
External Review: None — hotfix

## Stated Requirements

- "I got errors when trying to run it.  check the consoel logs"
- "/rad-hotfix"

## Why

Wide DFlash2 GDN verification graph construction fails in the `0.5.0-r2` preparation image during `Construct graph catalog` (`33/145`) with `RuntimeError: Unsupported function referenced: <function speculative_decode_short_conv_kernel ...>`, blocking Qwen3.8 DUO YaRN core export.

## What Changes

Invoke the `b12x.sequence.short_conv.speculative_decode_short_conv_kernel()` factory in the recipes fork (`hyperflare_recipes/components/gdn_recovery.py`) to bind the Triton `JITFunction`, add a CPU regression test in `tests/components/test_gdn_functional.py`, commit the fix on the recipes fork `deploy` branch, and rebuild the `0.5.0-r2` preparation image.

## Root Cause

wrong-abstraction: `b12x.sequence.short_conv.speculative_decode_short_conv_kernel` is a zero-argument getter returning `_speculative_decode_short_conv_kernel`, but upstream recipes commit `5b1e0320` imported the getter itself without calling it, so `warmup_triton` (`ignition/preparation/triton.py:45`) fails when Triton resolves `_prepare_convolved_inputs.fn.cache_key`.

## Blast Radius

1. ignition/preparation/triton.py:45 — `warmup_triton` compiles `prepare_kernel.fn`, surfacing Triton's `Unsupported function referenced` error when an imported symbol is not a `JITFunction`; no core-repo code change needed.
2. grepped `speculative_decode_short_conv_kernel` across the recipes fork — single hit in `hyperflare_recipes/components/gdn_recovery.py` (import line 31 and Triton call line 92); bind the returned `JITFunction` by calling the getter.
3. grepped `PreparedRecoveredRecurrence` across the recipes fork's `tests/components/test_gdn_functional.py` — existing functional test mocks `launch_triton` and skips `warmup_triton`; add a CPU regression test asserting `_speculative_decode_short_conv_kernel` is a `JITFunction` and `_prepare_convolved_inputs.fn.cache_key` resolves.
4. grepped `@triton.jit` across the recipes fork's `hyperflare_recipes/` inside the `0.5.0-r2` image — all other `b12x` Triton imports (`write_glm_pool`, `mxfp8_scale_offset`, `reduce_rows`, `prepare_index_query_kernel`) are real `JITFunction` objects; `gdn_recovery.py` is the sole uncalled kernel getter.
