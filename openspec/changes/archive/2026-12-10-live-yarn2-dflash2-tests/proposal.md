# Validate live 2x YaRN Qwen3.8 DFlash2 server across long-context probes

Tier: 2
Type: feature

## Stated Requirements

- "run tests against the live server"

## Why

The live Flare server at `http://127.0.0.1:8100` serves the `v0.7.3-r1` 2x YaRN Qwen3.8 Flash Next DFlash2 core (`Qwen3.6`, `max_model_len: 524288`, `max_concurrency: 16`, text and image modalities, `core_parameters: []`), enabled by the recipes fork patch `2753ae1a` that lifts upstream PR #164's 262,144-token DFlash2 rejection.
Long-context retrieval (`qualify/long_context_passkey.py`) already accepts `--base-url`, while sustained multi-hundred-token past-262k DFlash2 acceptance (`qualify/dflash2_long_context.py`) only starts its own Docker container, runs a fixed two-bucket `(320k, 200k)` pair, and has no multimodal M-RoPE (`rope_delta != 0`) check.
Extending `dflash2_long_context.py` for live-server sweeps and multimodal image prefixes lets all four no-restart YaRN + DFlash2 validation checks run reproducibly against the live endpoint and record durable results under `qualify/results/v0.7.3-r1/`.

## What Changes

- Add `--base-url` to `qualify/dflash2_long_context.py` (matching `qualify/long_context_passkey.py`) so it queries an already-running server after verifying `/health`, without starting or stopping a container.
- Add optional `--lengths` (comma-separated target prompt tokens) to `qualify/dflash2_long_context.py` to support multi-point sustained acceptance curves (such as `10000,200000,320000,500000`, sent longest-first to avoid prefix-cache reuse) while preserving the existing two-bucket `(past_native_tokens, sub_native_tokens)` default and summary contract unchanged.
- Add optional `--prepend-image` to `qualify/dflash2_long_context.py` to prepend a deterministic inline PNG (`data:image/png;base64,...`) to the catalog user message, exercising PR #164's temporal M-RoPE draft alignment (`rope_delta != 0`) at positions past 262,144 tokens and verifying image-token accounting.
- Add CPU unit tests in `tests/reference/test_dflash2_long_context.py` covering `--base-url` (healthy and unhealthy refusal), `--lengths` ordering and summary fields, and `--prepend-image` prompt construction.
- Run all four no-restart checks against `http://127.0.0.1:8100` (`Qwen3.6`, `524,288` context) and persist their summaries under `hyperflare-recipes/qualify/results/v0.7.3-r1/`: passkey retrieval (`8k–500k`), RULER four-hop variable tracking (`8k–500k`), sustained DFlash2 acceptance curve (`10k, 200k, 320k, 500k`), and multimodal past-262k retrieval + acceptance (`320k` with prepended image).
- Update `README.md` (and `docs/TODO.md` where the Qwen `v0.7.3-r1` served-check status changes) to record the measured 2x YaRN + DFlash2 results without restarting the live server.

## Capabilities

### Modified Capabilities

- `long-context-passkey-retrieval`: adds live-server (`--base-url`), multi-length sweep (`--lengths`), and multimodal M-RoPE (`--prepend-image`) requirements for `qualify/dflash2_long_context.py` alongside `qualify/long_context_passkey.py`.

## Impact

- Recipes fork (`~/dev/hyperflare-recipes` on `deploy`): `qualify/dflash2_long_context.py`, `tests/reference/test_dflash2_long_context.py`, and recorded JSON summaries under `qualify/results/v0.7.3-r1/`.
- Core fork (this repository): `README.md` and `docs/TODO.md` updated with the recorded live-server qualification results; no runtime Rust or preparation Python code changes.
- Live server (`http://127.0.0.1:8100`): receives sequential HTTP `/v1/chat/completions` and `/metrics` requests; never restarted or modified.

## Blast Radius

1. README.md:74 — active fork patch entry for YaRN-scaled `qwen38` contexts with DFlash2; cites qualification records.
2. docs/TODO.md:25 — tracks `v0.7.3-r1` served checks for Qwen, Muse Glimmer, and Elephant-1.
3. openspec/specs/long-context-passkey-retrieval/spec.md:1 — existing capability governing long-context retrieval and `--base-url` live-server probing.
4. grepped recipes fork `deploy` `qualify/dflash2_long_context.py` (lines 41-55, 99-158) — prompt builder, two-bucket `summary()`, container-only `run()`, and `main()` CLI parser; lacks `--base-url`, `--lengths`, and `--prepend-image`.
5. grepped recipes fork `deploy` `qualify/long_context_passkey.py` (lines 11-22, 198-238) — already supports `--base-url`, `--lengths`, `--task passkey|tracking`, and `--model-id`; used unchanged for passkey and tracking runs.
6. grepped recipes fork `deploy` `tests/reference/test_dflash2_long_context.py` (lines 1-124) — existing CPU unit tests for `dflash2_long_context.py` that must remain green and gain coverage for the new flags.
7. grepped recipes fork `deploy` `qualify/speculative_workload.py` (lines 28-29) — `SAMPLING` uses `temperature=1.0, top_k=20, top_p=0.95`, within the live server's `/v1/models` `sampling_ranges` (`temperature` `[0.7, 1.0]`, `top_p` `[0.8, 0.95]`).
8. grepped `GET /v1/models` and `GET /metrics` on localhost port 8100 — confirmed model id `Qwen3.6`, `max_model_len: 524288`, `input_modalities: ["text", "image"]`, `core_parameters: []`, and active fixed-width-8 (`7` drafts) DFlash2 rounds.
9. grepped `openspec/specs/` for `dflash2_long_context` — referenced only in `openspec/specs/long-context-passkey-retrieval/spec.md:11`; no other spec cites it.

Lessons consulted: `openspec/lessons.md` entries `serve-from-the-operators-running-profile`, `a-base-move-is-proven-by-a-served-export`, and `read-upstreams-contribution-rules-before-planning-a-pr`.
