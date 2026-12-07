# Design — drop-qwen38-dense-patches

## Approach

Remove every fork patch dedicated to Qwen3.8-27B dense checkpoints across `Raydius/hyperflare-recipes` and `Raydius/flare-local-inference`, restoring upstream `6c89721e` behavior on `qwen38_dense` and its shared components while keeping `elephant1`, `qwen38`, and `muse_glimmer_nvfp4` intact.

1. **Recipes fork — `qwen38_dense/` cleanup (7 of 10 files deleted or returned to zero diff):**
   - Delete fork-only DSpark files: `hyperflare_recipes/recipes/qwen38_dense/{dspark.py,dspark_config.py,dspark_weights.py}` and `hyperflare_recipes/reference/qwen38_dense_dspark.py`.
   - Revert `hyperflare_recipes/recipes/qwen38_dense/{bootstrap.py,config.py,contract.py,pool.py,recipe.py,weights.py}` byte-for-byte to upstream `base/current` (`6c89721e`). Upstream `bootstrap.py` already uses `getattr(weights, 'vision', None)`, so `_declared_weight_roots` works for `elephant1` without any fork edit.
   - Move `elephant1`'s frontend override into `hyperflare_recipes/recipes/elephant1/contract.py`: call upstream `_prepare(signatures, buffers, pool, vocabulary=vocabulary)` and update `result["frontend"]` on the returned dictionary (`ignition/preparation/contract.py:201-209` returns a plain dict without inspecting `frontend`). Update `tests/recipes/test_elephant1_attention.py` to match the dict-update pattern.
   - Keep only the three minimal `elephant1` hooks in `hyperflare_recipes/recipes/qwen38_dense/decoder.py`:
     - `Scratch.allocate` passes `key_heads=config.text.get("linear_num_key_heads", 16)` and `value_heads=config.text.get("linear_num_value_heads", 48)` to `GDNScratch.allocate` (matching `components/gated_delta.py` defaults so upstream's `tests/recipes/test_qwen38_dense_mlp_memory.py` reverts cleanly to upstream).
     - `_attention_query_dtype` takes `cache_dtype` and requires `cache_dtype == torch.float8_e4m3fn` for FP8 TMA prefill queries so Elephant-1's BF16 KV pages stay BF16.
     - `PreparedDecoder.__init__` accepts `attention=None` so Elephant-1 injects `BlockAttention`.
   - Remove all dense-27B hunks from `qwen38_dense/decoder.py`: `rotary_frequencies`, `scale=None` on `rotary_embeddings`, `self.rotary_scale`, and the unwindowed-draft `window is None` branch on `PreparedContextCapture`.

2. **Recipes fork — shared components and `qwen38` cleanup (all reverted to zero diff against upstream `6c89721e`):**
   - Revert `hyperflare_recipes/recipes/qwen38/recipe.py`'s `inspect_replacement` hunk (remove single-caller `geometry=None`, keeping `--draft-model` and `--steering-sidecar`).
   - Revert `hyperflare_recipes/components/rotary.py` wholly to `6c89721e` (drops `interpolated_frequencies`, whose sole caller was `qwen38_dense/dspark_config.py`).
   - Revert `hyperflare_recipes/components/dflash2_weights.py` wholly to `6c89721e` (drops `projector="dspark"`, Markov fields, `_LOADED_PREFIXES`, and `tensor_shapes`).
   - Revert `hyperflare_recipes/components/dflash2.py` wholly to `6c89721e` (drops `PreparedContext` `pages`/`slots`/`inverse`/`gain`, `_rotary(..., gain=)`, and the dead projector-less `PooledDraftScratch`/`PooledPreparedDraft` hunks that crash upstream's `muse_spark/test_dflash_cuda.py`).
   - Keep `DraftModelParameters` in `hyperflare_recipes/parameters.py` unchanged for `qwen38` and `muse_glimmer_nvfp4`.

3. **Recipes fork — tests and documentation:**
   - Delete six fork-only test files: `tests/recipes/test_qwen38_dense_dspark_{config,cuda,layout}.py`, `tests/recipes/test_qwen38_dense_rope_scaling.py`, `tests/reference/test_qwen38_dense_dspark.py`, and `tests/components/test_rotary_interpolation.py`.
   - Revert `tests/recipes/test_qwen38_dense_norm_rope_and_terminal_prefill_cuda.py` and `tests/recipes/test_qwen38_dense_mlp_memory.py` wholly to `6c89721e`.
   - Trim `daisyrose-27b` and dense DSpark cases from `tests/cli/test_commands.py`, `tests/cli/test_models.py`, `tests/cli/test_draft_checkpoints.py` (preserving `qwen38` and `muse_glimmer_nvfp4` `--draft-model` tests), and `tests/recipes/test_qwen38_dense_vision.py`.
   - Add a lightweight CPU unit test in `tests/recipes/test_elephant1_config.py` exercising `qwen38_dense.decoder.Scratch.allocate` and `_attention_query_dtype` under Elephant-1's 16/32 GDN head counts and BF16 KV cache dtype.
   - Preserve `tests/preparation/test_weight_declarations.py` (`test_dense_weight_roots_accept_elephant1_weights`) and `tests/recipes/test_declarations.py` (reservation width-16 fix per `openspec/lessons.md#a-declared-cost-may-be-a-reservation-not-an-allocation`; guard `getattr(draft, "load", None) or draft.DraftConfig.load` so `nemotron_h` stays safe).
   - Update `README.md` (retire dense DSpark/DaisyRose and dense YaRN rows; drop `qwen38_dense` from `--draft-model`), revert dense DSpark/DaisyRose/YaRN paragraphs in `docs/model-preparation.md`, and remove obsolete dense-27B items from `docs/TODO.txt` while keeping the Elephant-1 decoder test item.

4. **Core fork (`flare-local-inference`) — documentation and specs only:**
   - Leave all Rust (`helios/`, `flare/`, `flare-cli/`) and Python (`ignition/`) source files untouched (`--recipe` stays required to disambiguate `elephant1` from `qwen38_dense` for `Qwen3_5ForConditionalGeneration`).
   - Update `README.md` to move dense Qwen DSpark/DaisyRose-27B and dense Qwen YaRN from Active to Retired (noting that already-exported DaisyRose/DSpark cores keep loading in Helios), drop `qwen38_dense` from the `--draft-model` entry, and trim stale dense-DSpark mentions in lines 36 and 116.
   - Revert the fork's dense Qwen DSpark paragraph in `docs/mtp-design.md` back to upstream `de91bf16a`.
   - Remove the DaisyRose-27B DSpark profile checklist item from `docs/TODO.md`.
   - Do not modify `pyproject.toml` or `uv.lock` in `hyperflare-recipes` (core runtime is unchanged; lockfile updates happen at the next release tag per `FORK.md`).

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

Reviewer points recorded verbatim:
- 1. Revert `qwen38_dense` cleanly to upstream `6c89721e` except for three minimal Elephant-1 hooks in `decoder.py`. — ACCEPTED: deleted the three dense DSpark modules and reference, and reverted `bootstrap.py`, `config.py`, `contract.py`, `pool.py`, `recipe.py`, and `weights.py` wholly to `6c89721e` — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 2. Eliminate two of the five `elephant1` hooks in `qwen38_dense/` and keep the three `decoder.py` hooks in place (`bootstrap.py` already uses `getattr(weights, 'vision', None)` upstream; move `contract.py`'s `frontend` override into `elephant1/contract.py`; use `.get()` defaults in `decoder.py` `Scratch.allocate` so `test_qwen38_dense_mlp_memory.py` reverts cleanly). — ACCEPTED: reverted `bootstrap.py`, `contract.py`, and `test_qwen38_dense_mlp_memory.py` to upstream, moved the dict override to `elephant1/contract.py`, and kept `.get()` defaults in `decoder.py` — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 3. Revert all three shared component files (`rotary.py`, `dflash2_weights.py`, `dflash2.py`) and `qwen38/recipe.py` (`geometry=` on `inspect_replacement`) while leaving `DraftModelParameters` intact for `qwen38` and `muse_glimmer_nvfp4`. — ACCEPTED: reverted all four files' dense-27B hunks (three files wholly) and kept `DraftModelParameters` for `qwen38` and `muse_glimmer_nvfp4` — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 4. Keep core `ignition/` and `helios/` code untouched and restrict core repo edits to documentation and specifications (`--recipe` remains needed for `elephant1` vs `qwen38_dense`). — ACCEPTED: no core runtime or CLI source edits planned — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 5. Missed core specification: `openspec/specs/rope-scaled-export/spec.md` still requires dense Qwen3.8 YaRN and references the DSpark draft. — ACCEPTED: added `specs/rope-scaled-export/spec.md` delta removing the dense Qwen3.8 YaRN requirement and DSpark draft reference, and added it to `proposal.md` — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 6. Dead and broken projector-less DFlash hunks in `hyperflare_recipes/components/dflash2.py` (`PooledDraftScratch`/`PooledPreparedDraft` crash upstream's `muse_spark/test_dflash_cuda.py`). — ACCEPTED: reverted `components/dflash2.py` wholly to `6c89721e`, eliminating both dense-DSpark hooks and that latent regression — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 7. Full test-file blast radius in `hyperflare-recipes/tests/` including `tests/cli/test_commands.py:65` alongside `test_models.py`, `test_draft_checkpoints.py`, `test_qwen38_dense_vision.py`, and six deleted test files. — ACCEPTED: included `tests/cli/test_commands.py` and the full test deletion/trim list in `proposal.md`, `design.md`, and `tasks.md` — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 8. Recipes documentation cleanup across `README.md`, `docs/model-preparation.md`, and `docs/TODO.txt` (keeping Elephant-1 decoder test item). — ACCEPTED: scoped recipes documentation updates to those exact sections — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 9. Silent Elephant-1 preparation breakage if `qwen38_dense/decoder.py` is over-reverted; add a lightweight CPU unit test asserting `Scratch.allocate` and `_attention_query_dtype` under Elephant-1's 16/32 head counts and BF16 cache dtype. — ACCEPTED: added a dedicated CPU unit test task in `tests/recipes/test_elephant1_config.py` guarding both hooks — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 10. Upstream `qwen38_dense` declaration and reservation test failure on `tests/recipes/test_declarations.py`; keep the reservation fix and guard `getattr(draft, "load", None) or draft.DraftConfig.load` for `nemotron_h`. — ACCEPTED: kept `tests/recipes/test_declarations.py` reservation fix and added the safe `getattr` guard — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 11. `--draft-model` regression on remaining recipes if `DraftModelParameters` or its `qwen38`/`muse_glimmer_nvfp4` tests are dropped. — ACCEPTED: dropped `draft_model` only from `qwen38_dense/recipe.py` and kept `DraftModelParameters` and all `qwen38`/`muse_glimmer_nvfp4` tests — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
- 12. Two-repository lockfile pairing (`pyproject.toml`/`uv.lock`) and noting in retired patch entries that already-exported DaisyRose/DSpark cores keep loading in Helios. — ACCEPTED: left `pyproject.toml`/`uv.lock` untouched until the next release tag and recorded backward-loadability of existing cores in `README.md` — serves "I want to simplify this fork by dropping any specific patch support for Qwen3.8-27B dense checkpoints"
