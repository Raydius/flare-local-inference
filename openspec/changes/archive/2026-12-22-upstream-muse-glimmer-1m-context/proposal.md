# Submit upstream hyperflare-recipes PR raising muse_glimmer context to 1,048,576

Tier: 2
Type: bug

## Stated Requirements

- "help me submit #1 and #2 if they are still relevant"
- "1M context + BF16 KV doc update only (drops unrequested --draft-model flag)" — conflict: `openspec/specs/upstream-contribution-branch/spec.md:45-67` and `../hyperflare-recipes` `docs/design-review.md` (lines 156–161) prohibit claiming upstream branch GPU qualification from fork-built core `gb202-tp1-202612221008`, so `docs/models/gemma4-and-muse.md` keeps `--kv-cache-dtype bf16` marked not yet GPU-qualified on the PR branch while reporting fork BF16 serve and passkey evidence in the PR body.
- "Run a fast passkey check (320K + 520K, ~3-5 min) on live http://127.0.0.1:8100"
- Not included: `--draft-model` (`DraftModelParameters`) — "1M context + BF16 KV doc update only (drops unrequested --draft-model flag)"

## Root Cause

missing-edge-case: `hyperflare_recipes/recipes/muse_glimmer/recipe.py:205` on `local-inference-lab/hyperflare-recipes` `upstream/main` (`92d9f7f3f`) sets `RECIPE.context = 262_144` even though both `Muse-Glimmer-1.5-30B-NVFP4` and its paired DFlash2 assistant declare `max_position_embeddings: 1048576`, `hyperflare_recipes/recipes/muse_glimmer/bootstrap.py:115` validates contexts up to `1_048_576`, `docs/models/gemma4-and-muse.md:53` and `docs/model-preparation.md:230` advertise up to 1M context, and `ignition/parameters.py:1060` exposes no export CLI flag to raise context above `RECIPE.context` (whereas `ignition/planning.py:394-417` already caps `Plan.context` by available GPU pages so 32 GiB GPUs continue to fit when `RECIPE.context = 1_048_576`).

## Blast Radius

1. `ignition/planning.py:394-417` — `Plan.declared_context`, `Plan.context`, and `Plan.fits` confirm `Plan.fits` gates on `minimum_pages` rather than `demand_pages`, so raising `RECIPE.context` to `1_048_576` preserves 32 GiB GPU planning while allowing 96+ GiB GPUs to serve full 1M context.
2. `openspec/specs/upstream-contribution-branch/spec.md:1` — governs clean `pr/*` branch extraction on `upstream/main`, `.githooks/commit-msg` design-review attestation, pristine-base validation diff, and source-attributed hardware/passkey evidence.
3. grepped `context=` across `../hyperflare-recipes` `upstream/main` (`92d9f7f3f`) `hyperflare_recipes/recipes/muse_glimmer/recipe.py` (line 205) — sets `context=262_144` while 13 other 1M-capable upstream recipes set `context=1_048_576`.
4. grepped `context` across `../hyperflare-recipes` `upstream/main` (`92d9f7f3f`) `hyperflare_recipes/recipes/muse_glimmer/bootstrap.py` (lines 115, 196-198, 221, 247, 646) — already validates `128 <= context <= 1_048_576`, checks checkpoint `max_position_embeddings`, and sizes `BatchInputs.page_table` by `blocks = context // 128` (+128 KiB at concurrency 4, +1 MiB at concurrency 32).
5. grepped `262_144` and `muse_glimmer` across `../hyperflare-recipes` `upstream/main` (`92d9f7f3f`) `tests/recipes/test_muse_glimmer.py` (lines 89-93, 281-298) — asserts `context == 262_144` in `test_assistant_geometry_and_costs` and exercises 32 GiB SM120 planning in `test_vision_memory_accounting_replicated_on_tp2_and_relieved_by_language_model_only`.
6. grepped `muse_glimmer` across `../hyperflare-recipes` `upstream/main` (`92d9f7f3f`) `docs/models/gemma4-and-muse.md` (lines 44-56) and `docs/model-preparation.md` (line 230) — document `262,144` default context ("up to 1,048,576" / "up to 1M") and note `--kv-cache-dtype bf16` as not yet GPU-qualified.
7. grepped `../hyperflare-recipes` `deploy` `README.md` (line 36) — fork patch table row tracking `muse_glimmer` 1M context, to record the opened upstream PR link.
8. grepped `openspec/lessons.md` headings — consulted: `read-upstreams-contribution-rules-before-planning-a-pr`, `check-upstream-for-the-fix-before-writing-it`, and `upstream-moves-mid-replay-refreeze`.
9. grepped live `local-inference-lab/hyperflare-recipes` `upstream/main` (`92d9f7f3f`) and open PRs via `gh pr list` — no landed commit or open PR raises `muse_glimmer` `RECIPE.context` to `1_048_576`.
