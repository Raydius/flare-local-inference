# Verification — drop-qwen38-dense-patches

## Verdict: PASS
Date: 2026-12-06
Tier: 2

## Findings
none

### Advisory notes (low)
- Sibling recipes `README.md` (line 34) — low: the `elephant1` row lists `hyperflare_recipes/recipes/elephant1/`, `components/weights.py`, and `gated_delta.py` without naming `qwen38_dense/decoder.py`, which is now the sole modified file under `qwen38_dense/` and carries the three hooks required by `elephant1`.
  Dimension: Reviewed
- Sibling recipes `README.md` (lines 48-51) — low: the recorded full-suite CPU totals predate deleting the six Qwen3.8-27B dense test files; targeted CPU verification passed (605 passed, 24 skipped in `hyperflare-recipes`; 6 passed in `flare-local-inference`), while GPU checks (`test_elephant1_attention.py` CUDA cases, `test_qwen38_dense_norm_rope_and_terminal_prefill_cuda.py`, `muse_spark/test_dflash_cuda.py`) and two deselected unmodified upstream baseline CPU tests (`test_dense_image_catalog_declares_qwen_layout_and_passes_native_contract_validation`, `test_rectangular_recipe_defaults_prepare_bounded_speculative_coverage`) remain unrun.
  Dimension: Reviewed
