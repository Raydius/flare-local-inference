# Cut upstream hyperflare-recipes PR branch allowing YaRN-scaled Qwen3.8 contexts with DFlash2

Tier: 2
Type: feature

## Stated Requirements

- "What is the process to now cut an upstream PR branch?"
- "proceed in that order"

## Why

Upstream `local-inference-lab/hyperflare-recipes` PR #164 (`ddf4c768`) added three checks in the `qwen38` recipe rejecting any `--speculative-method dflash2` serving context above the pinned draft checkpoint's declared `max_position_embeddings` (`262,144`), citing concern over out-of-range draft rotary indexing.
The DFlash2 draft does not allocate a `max_position_embeddings`-sized rotary table: its five layers hold 2,048-position sliding-window KV rings (`positions.remainder(self.window)`) and compute rotary angles on the fly from temporal positions (`_rotary` and `rotary_cos_sin`).
On `v0.7.3-r1`, live 2× YaRN (`524,288` context) serving on core `gb202-tp1-202612100716` (`local-inference-lab/Qwen3.8-Flash-Next-NVFP4-MXFP8-CSF-QAD` + pinned `incoai/Qwen3.8-Flash-Next-DFlash2`) and SM120 GPU CUDA-graph tests up to `1,048,575` confirm the pairing works cleanly; preparing a clean upstream PR branch on `upstream/main` (`4777ba3b`) lifts that unnecessary rejection upstream.

## What Changes

- Cut a clean worktree branch `pr/qwen38-yarn-dflash2` on the current `upstream/main` tip (`4777ba3b`, re-checked for freshness before branching) in `/home/rjdollete/dev/hyperflare-recipes` alongside a pristine `upstream/main` baseline worktree.
- Port only the patch's own hunks onto `pr/qwen38-yarn-dflash2`:
  - Remove the three `qwen38` rejections (`hyperflare_recipes/recipes/qwen38/recipe.py:171-178`, `hyperflare_recipes/recipes/qwen38/bootstrap.py:259-263`, and `bootstrap.py:800`) while preserving `DFlash2Config.validate_context` in `components/dflash2_geometry.py` and `EXPECTED["max_position_embeddings"]` in `qwen38/draft_config.py`.
  - Update `docs/models/qwen38.md:77-78` to document YaRN + DFlash2 pairing up to `1,048,576` tokens (while keeping SM103 rejected).
  - Update `tests/recipes/test_qwen38_dflash_preparation.py` with `test_dflash_allows_yarn_context_above_draft_limit`, `test_dflash_rotary_cos_sin_precision_past_draft_limit`, and `test_qwen38_dflash_rotary_past_draft_max_position_cuda_graph` (`524,280` and `1,048,556`, `rope_delta=-182`), keeping `test_dflash_rejects_context_above_draft_limit` covering `DFlash2Config.validate_context`.
- Exclude all fork-only files (`qualify/` scripts/results, fork `README.md` tables, `openspec/`, `pyproject.toml`).
- Validate targeted CPU suites on both `pr/qwen38-yarn-dflash2` and pristine `upstream/main` (baseline `comm` diff showing zero branch-only failures), run `ruff` and `py_compile`, and run GPU CUDA tests (`FLARE_RUN_CUDA_TESTS=1`) on GPU 1 (`RTX 5060 Ti`, SM120) directly against the PR branch without stopping Flare on GPU 0.
- Commit with `Signed-off-by: Ray Dollete <ray@raydollete.com>` and `Design-Signed-Off-By: Antigravity (Gemini 4 Neon); design-review=0a4a` (verified by `.githooks/commit-msg`), push `origin pr/qwen38-yarn-dflash2`, and open the PR against `local-inference-lab/hyperflare-recipes` `main` with a four-part body, source-attributed evidence, explicit limitations, and `Discord: djRadRacer`.

## Capabilities

### Modified Capabilities

- `config-driven-rope-scaling`: adds the requirement that YaRN-scaled Qwen3.8 contexts up to 1,048,576 tokens pair with `--speculative-method dflash2` while keeping `DFlash2Config.validate_context` intact and rejecting contexts above 1,048,576.

## Impact

- Recipes repository (`/home/rjdollete/dev/hyperflare-recipes`): new isolated worktree branch `pr/qwen38-yarn-dflash2` pushed to `origin` and PR opened against `local-inference-lab/hyperflare-recipes` `main`; local `deploy` branch stays untouched.
- Core repository (`flare-local-inference`): no runtime or preparation code changes; `README.md` active patch note updated with the opened upstream PR link.
- GPU 1 (`RTX 5060 Ti`): runs synthetic CUDA-graph tests in `local/flare-ignition:0.7.3-r1` without touching the live Flare server on GPU 0.

## Blast Radius

1. README.md:74 — active fork patch entry for YaRN-scaled `qwen38` contexts with DFlash2; records upstream PR link once opened.
2. openspec/specs/config-driven-rope-scaling/spec.md:1 — existing upstream YaRN capability gaining the DFlash2 pairing requirement.
3. openspec/specs/upstream-contribution-branch/spec.md:1 — governing rules for clean `pr/*` branches, commit trailers, baseline validation, and source-attributed PR evidence.
4. grepped recipes `upstream/main` (`4777ba3b`) `hyperflare_recipes/recipes/qwen38/recipe.py` (lines 171-178) — `Qwen38Parameters.validate` `draft_limit` `UsageError` check.
5. grepped recipes `upstream/main` (`4777ba3b`) `hyperflare_recipes/recipes/qwen38/bootstrap.py` (lines 259-263, 800) — `PreparationConfig.__post_init__` `draft_limit` `ValueError` check and `_prepare_model` `draft_config.validate_context(config.context)` call.
6. grepped recipes `upstream/main` (`4777ba3b`) `docs/models/qwen38.md` (lines 71-78) — documents that planning rejects DFlash2 above 262,144 tokens.
7. grepped recipes `upstream/main` (`4777ba3b`) `tests/recipes/test_qwen38_dflash_preparation.py` (lines 248-286, 584-725) — `test_dflash_rejects_context_above_draft_limit` and `test_qwen38_dflash_prefill_context_and_draft_attention_mrope_cuda_graph`.
8. grepped recipes `upstream/main` (`4777ba3b`) `docs/design-review.md` — SHA-256 prefix is `0a4a` (updated since fork base `8ce927aa`'s `6902`); read in full along with `upstream/main:AGENTS.md`.
9. grepped `gh pr list --repo local-inference-lab/hyperflare-recipes --author Raydius` — past PRs #109 and #119 carry `Discord: djRadRacer`.

Lessons consulted: `openspec/lessons.md` entries `read-upstreams-contribution-rules-before-planning-a-pr`, `upstream-moves-mid-replay-refreeze`, and `serve-from-the-operators-running-profile`.
