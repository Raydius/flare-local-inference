# Drop fork patches specific to Qwen3.8-27B dense checkpoints

Tier: 2
Type: feature

## Stated Requirements

- "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints, as I'm no longer pursuing those optimizations."

Assumed: Keep upstream's stock `qwen38_dense` recipe and its default DFlash2 path unchanged; drop only the fork's dense-27B patches (DSpark drafting, `daisyrose-27b`, dense YaRN context, and `--draft-model` on `qwen38_dense`).
Assumed: Keep the `elephant1` recipe working by retaining the three decoder hooks it imports from `qwen38_dense/decoder.py` (`Scratch.allocate` GDN head counts, `_attention_query_dtype` FP8 cache check, `PreparedDecoder(..., attention=...)`) while moving the `frontend` contract override into `elephant1/contract.py` so `qwen38_dense/{bootstrap,contract}.py` revert cleanly to upstream.
Assumed: Keep `DraftModelParameters` (`--draft-model`) for `qwen38` and `muse_glimmer_nvfp4`.
Assumed: Update both forks' documentation, patch tables, and OpenSpec capability records (`qwen38-dense-dspark` and `rope-scaled-export`) without cutting a new release tag or building a release image in this change.

## Why

The fork carries two active patch sets dedicated to Qwen3.8-27B dense checkpoints—DSpark drafting with the `daisyrose-27b` alias, and config-driven YaRN context on `qwen38_dense`—plus `--draft-model` wiring on `qwen38_dense` and single-caller hooks in shared components (`rotary.py`, `dflash2_weights.py`, `dflash2.py`, and `qwen38/recipe.py`). Those optimizations are no longer pursued and add rebase maintenance across every upstream move. Removing them returns ten modified files in the recipes fork to zero diff against upstream `6c89721e`, eliminates a latent `PooledDraftScratch` bug in `components/dflash2.py`, and keeps upstream's `qwen38_dense` recipe and the fork's `elephant1` recipe intact.

## What Changes

- Remove Qwen3.8-27B DSpark drafting and the `daisyrose-27b` alias from the recipes fork (`dspark.py`, `dspark_config.py`, `dspark_weights.py`, `reference/qwen38_dense_dspark.py`, DSpark branches in `qwen38_dense`, and their tests).
- Remove config-driven YaRN scaling from `qwen38_dense` (`config.py`, `decoder.py`, `bootstrap.py`, `recipe.py`, and its tests) and remove the single-caller `geometry=` parameter on `qwen38`'s `inspect_replacement`.
- Remove `--draft-model` composition from `qwen38_dense` (retaining `DraftModelParameters` for `qwen38` and `muse_glimmer_nvfp4`).
- Revert `qwen38_dense/{bootstrap,config,contract,pool,recipe,weights}.py` and shared components `components/{rotary,dflash2_weights,dflash2}.py` wholly to upstream `6c89721e` (moving `elephant1`'s `frontend` contract override onto the dict returned in `elephant1/contract.py`).
- Preserve the three `elephant1` hooks in `qwen38_dense/decoder.py` (with `.get()` defaults on GDN head counts so `test_qwen38_dense_mlp_memory.py` reverts to upstream), add a CPU unit test guarding Elephant-1's `Scratch.allocate` and `_attention_query_dtype` behavior, and preserve the reservation test fix in `tests/recipes/test_declarations.py` (`openspec/lessons.md#a-declared-cost-may-be-a-reservation-not-an-allocation`).
- Move the dense Qwen DSpark/DaisyRose and dense Qwen YaRN entries from Active to Retired in both repositories' `README.md`, remove stale dense-DSpark/YaRN sections from `docs/mtp-design.md`, `docs/TODO.md`, and the recipes fork's `docs/model-preparation.md` and `docs/TODO.txt`, and record the retired requirements in spec deltas on `qwen38-dense-dspark` and `rope-scaled-export`.

## Capabilities

### New Capabilities

- none

### Modified Capabilities

- `qwen38-dense-dspark`: retire all eleven requirements as the fork drops dense-27B DSpark, `daisyrose-27b`, dense YaRN, and dense image-cost patch support in favor of upstream `qwen38_dense`.
- `rope-scaled-export`: remove the dense Qwen3.8 YaRN requirement and drop the DSpark draft example from the Flash Next rotary attention-factor scenario.

## Impact

- `Raydius/hyperflare-recipes`: deletes 10 fork-only files, reverts 10 modified production files and 2 test files to upstream `6c89721e`, trims `qwen38_dense/decoder.py` to three Elephant-1 hooks, updates `elephant1/contract.py` and shared CLI/recipe tests, adds a CPU unit test for Elephant-1's decoder hooks, and updates `README.md`, `docs/model-preparation.md`, and `docs/TODO.txt`.
- `Raydius/flare-local-inference`: documentation and OpenSpec updates only (`README.md`, `docs/mtp-design.md`, `docs/TODO.md`, `openspec/specs/qwen38-dense-dspark/spec.md`, and `openspec/specs/rope-scaled-export/spec.md`); no Rust or Python runtime code changes.

## Blast Radius

1. README.md:71 — Active patch entries for dense Qwen DSpark/DaisyRose-27B (lines 71-73), dense Qwen YaRN (lines 74-76), `qwen38_dense` under `--draft-model` (lines 77-79), RTX 5060 Ti test note (line 36), and retired dense image-input note (line 116).
2. docs/mtp-design.md:10 — Dense Qwen DSpark description paragraph added by the fork.
3. docs/TODO.md:122 — Open checklist item for moving the DaisyRose-27B DSpark profile to `v0.6.2-r1`.
4. openspec/specs/qwen38-dense-dspark/spec.md:1 — Durable specification covering dense Qwen DSpark, `daisyrose-27b`, dense YaRN, and dense image input.
5. openspec/specs/rope-scaled-export/spec.md:39 — Durable specification containing the dense Qwen3.8 YaRN requirement and DSpark draft reference (line 22).
6. grepped `qwen38_dense|dspark|daisyrose` across core `git diff base/current..deploy -- ':!openspec/'` — found only `README.md`, `docs/TODO.md`, `docs/cli-design.md` (already lists only `muse_glimmer_nvfp4` and `qwen38`), and `docs/mtp-design.md`; no Rust or Python code in core carries dense-27B patches.
7. grepped `git diff --stat base/current..deploy -- hyperflare_recipes/recipes/qwen38_dense` across the recipes fork — 10 files: delete `dspark.py`, `dspark_config.py`, `dspark_weights.py`; revert `bootstrap.py`, `config.py`, `contract.py`, `pool.py`, `recipe.py`, `weights.py` wholly to upstream `6c89721e`; trim DSpark/YaRN from `decoder.py` while keeping three Elephant-1 hooks (`Scratch.allocate` GDN head counts with `.get()` defaults, `_attention_query_dtype` FP8 cache check, `PreparedDecoder` `attention=`).
8. grepped `qwen38_dense` across the recipes fork's `hyperflare_recipes/` — confirmed `elephant1` (`attention.py`, `bootstrap.py`, `contract.py`) is the only non-`qwen38_dense` importer; upstream `qwen38_dense/bootstrap.py` already uses `getattr(weights, 'vision', None)` and `elephant1/contract.py` can set `contract["frontend"]` on the returned dictionary.
9. grepped `inspect_replacement` across the recipes fork's `hyperflare_recipes/` — `qwen38_dense/recipe.py` is the sole caller of the `geometry=` keyword on `qwen38/recipe.py`'s `inspect_replacement`; revert that hunk to upstream `6c89721e`.
10. grepped `interpolated_frequencies` across the recipes fork — sole non-test caller is `qwen38_dense/dspark_config.py`; revert `components/rotary.py` to upstream `6c89721e` and delete `tests/components/test_rotary_interpolation.py`.
11. grepped `projector=|markov_head|dflash2_weights` across the recipes fork — sole caller of `projector="dspark"` and Markov weight loading in `components/dflash2_weights.py` is `qwen38_dense/dspark_weights.py`; revert `components/dflash2_weights.py` to upstream `6c89721e`.
12. grepped `PreparedContext(|PooledDraftScratch|PooledPreparedDraft` across the recipes fork — sole caller of `_rotary(..., gain=)` and `PreparedContext` `pages`/`slots`/`inverse`/`gain` in `components/dflash2.py` is `qwen38_dense/dspark.py`, and the remaining `PooledDraftScratch`/`PooledPreparedDraft` projector-less hunks are dead leftovers that crash upstream's `muse_spark/test_dflash_cuda.py`; revert `components/dflash2.py` wholly to upstream `6c89721e`.
13. grepped `git diff --name-only base/current..deploy -- tests/ hyperflare_recipes/reference/` across the recipes fork — delete `reference/qwen38_dense_dspark.py`, `tests/recipes/test_qwen38_dense_dspark_config.py`, `tests/recipes/test_qwen38_dense_dspark_cuda.py`, `tests/recipes/test_qwen38_dense_dspark_layout.py`, `tests/recipes/test_qwen38_dense_rope_scaling.py`, `tests/reference/test_qwen38_dense_dspark.py`, and `tests/components/test_rotary_interpolation.py`; revert `tests/recipes/test_qwen38_dense_norm_rope_and_terminal_prefill_cuda.py` and `tests/recipes/test_qwen38_dense_mlp_memory.py` to upstream `6c89721e`; trim dense DSpark/DaisyRose cases from `tests/cli/test_commands.py`, `tests/cli/test_draft_checkpoints.py`, `tests/cli/test_models.py`, and `tests/recipes/test_qwen38_dense_vision.py`; update `tests/recipes/test_elephant1_attention.py` for `elephant1/contract.py` and add a CPU unit test for Elephant-1's `decoder.py` hooks; keep `tests/preparation/test_weight_declarations.py` and `tests/recipes/test_declarations.py` intact.
14. grepped `daisyrose|qwen38_dense|dspark` across the recipes fork's `README.md`, `docs/model-preparation.md`, and `docs/TODO.txt` — retire dense DSpark/DaisyRose and dense YaRN rows in `README.md`, revert dense DSpark/DaisyRose/YaRN paragraphs in `docs/model-preparation.md` (keeping upstream Qwen3.8-27B DFlash2 docs), and remove obsolete dense DSpark/DaisyRose/YaRN items in `docs/TODO.txt` (keeping the Elephant-1 decoder test entry).
