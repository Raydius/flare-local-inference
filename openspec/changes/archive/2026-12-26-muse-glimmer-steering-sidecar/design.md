# Design — muse-glimmer-steering-sidecar

## Approach

See `proposal.md` for motivation and stated requirements. This change lands across two repositories without modifying any Helios, protobuf, `ignition`, or FlashInfer source code:

1. **Recipes worktree (`~/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr`, branch `wt/glimmer-1-5-steering-sidecar-pr-238tlr` at `bfa22a12a`)**:
   - **Commit 1 (atomic PR #689 backport):** Cherry-pick upstream `local-inference-lab/hyperflare-recipes` PR #689 (`2c2ef761df2530d0c4410e8523d28cf5924d3c30`) as one self-contained commit touching its exact 11 files (`hyperflare_recipes/recipes/muse_glimmer/{bootstrap,contract,decoder,recipe,weights}.py`, `.github/workflows/python-cpu.yml`, `docs/{TODO.txt,model-development.md,model-preparation.md,models/gemma4-and-muse.md}`, `tests/recipes/test_muse_glimmer_steering.py`).
     - Resolve `hyperflare_recipes/recipes/muse_glimmer/recipe.py` (1 conflict hunk) by keeping both sides: preserve the fork's `dtype="bf16"` default, `draft_model: DraftModelParameters`, and `context=1_048_576` while adding PR #689's `steering_sidecar` parameter, `_pinned_steering_digests`, `__post_init__`, `validate()`, `pinned_steering_sidecar_sha256()`, `manifest_parameters()`, and `prepare()` pin call.
     - Resolve `docs/model-preparation.md` (1 conflict hunk) by appending `, --steering-sidecar` to the `muse_glimmer` catalog row while keeping the fork's existing context and flag text.
     - Inspect auto-merged `docs/TODO.txt` and `.github/workflows/python-cpu.yml` to confirm clean placement with no dropped fork entries.
     - Keep `pyproject.toml`, `uv.lock`, and both pins (`ignition@aacb8a89b27ddac72511801be83ded9f54cbf0f2`, `flashinfer@c0f8a318`) byte-identical.
   - **Commit 2 (Active patches table):** Add a temporary row in `hyperflare-recipes/README.md` under `## Patches in this repository` naming PR #689 (`--steering-sidecar` for `muse_glimmer`) and stating it is dropped at the next rebase after upstream merges #689.
   - **Targeted CPU tests (GPU-less container, before image build):** Because `vllm-env/build/flare-ignition/Dockerfile` runs `uv sync --locked --python 3.12 --no-cache` without `--extra test` and `COPY . .` precedes `cargo build`, pre-validate the recipes worktree by running `tests/recipes/test_muse_glimmer_steering.py` and `tests/recipes/test_muse_glimmer.py` inside a GPU-less `local/flare-ignition:0.7.10-r1` container (`--network none`, no `--gpus`, `CUDA_VISIBLE_DEVICES=""`, `HF_HUB_OFFLINE=1`) mounting `$HOME` worktree paths directly (never `/tmp`), supplying `pytest` over `/opt/flare/.venv/bin/python` via host `site-packages` appended after container `site-packages` (or mounted `~/.cache/uv`). Expected: `19 passed, 23 skipped`. This catches any conflict error in seconds before paying for a Rust rebuild.

2. **Host image build and sidecar staging (GPU-free, outside git trees, parallelizable)**:
   - Check free disk space on `/` before building (`>= 50 GiB` margin).
   - Build `local/flare-ignition:0.7.10-r2` using `FLARE_RECIPES_SRC=/home/rjdollete/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr ~/LocalApps/vllm-env/build/flare-ignition/build.sh aacb8a89b27ddac72511801be83ded9f54cbf0f2 <recipes-head-sha> 0.7.10-r2`, passing the pinned core SHA `aacb8a89b27ddac72511801be83ded9f54cbf0f2` explicitly because core `deploy` (`e37879247`) is ahead of `uv.lock`. Keeping `pyproject.toml`, `uv.lock`, and FlashInfer `c0f8a318` unchanged preserves the exact 16-hex kernel toolchain key so `0.7.10-r2` reuses `0.7.10-r1`'s warmed kernel cache.
   - In parallel with `build.sh`, download `steering/cobalt-muse-glimmer-lda-v2.safetensors` from Hugging Face `JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE` at revision `c0556d6c3e` to a temporary file under `~/models/JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE/steering/`, verify exact size `3,096,284` bytes and SHA-256 `7c825c077f3b28686b6e63b6f08de9fe8ba45c8b339bebc63b0ceace53aecd47`, atomically rename to `cobalt-muse-glimmer-lda-v2.safetensors`, and confirm readable file permissions (`0644`).
   - Once both finish, verify inside an unmounted GPU-less `local/flare-ignition:0.7.10-r2` container (`--network none`, no `--gpus`, `CUDA_VISIBLE_DEVICES=""`, `HF_HUB_OFFLINE=1`) that `ignition export /ckpt --recipe muse_glimmer --help` (and `ignition export muse-glimmer-1.5-30b-nvfp4 --help`) lists both `--steering-sidecar` and `--draft-model`, and validate loading the mounted Cobalt sidecar on CPU through `local/flare-ignition:0.7.10-r2`'s `MuseGlimmerParameters.validate()`, `manifest_parameters()`, and `SteeringSidecarV2.load(..., torch.device("cpu"), hidden_size=6656, layer_count=52, label="Muse-Glimmer")`.

3. **Core worktree (`~/dev/flare-local-inference.worktrees/glimmer-steering-rebase-or-patch-h9oukd`, branch `wt/glimmer-steering-rebase-or-patch-h9oukd` at `e37879247`)**:
   - Add a temporary entry to `README.md` under `## Active patches` documenting the recipes-fork backport of PR #689 (`--steering-sidecar` for `muse_glimmer`), noting that GPU export and live serving of steered `muse_glimmer` remain unrun on this fork and naming its removal at the next rebase once upstream merges #689.
   - Keep `openspec/` change artifacts (including the ready-to-run export plan below) in this repository.

4. **Two-repository landing sequence (post-verify)**:
   - Land `hyperflare-recipes` separately from core `/rad-close`: fast-forward `~/dev/hyperflare-recipes` `deploy` to `wt/glimmer-1-5-steering-sidecar-pr-238tlr` and push `origin/deploy` (no release tag, no upstream push).
   - Archive and close this change in `flare-local-inference` via `/rad-archive` and `/rad-close`, satisfying `.githooks/commit-msg` (four ordered headings plus personal `Audit-Attestation:` and `Design-Signed-Off-By:` trailers per `openspec/lessons.md#rad-close-satisfies-repo-commit-msg-hook`).

## Decisions

- **Local backport over full rebase:** Backporting PR #689 onto `bfa22a12a` avoids the FlashInfer pin bump (required by upstream `519292fed`'s `b12x.preparation.get_active_sm_count`) and `protoc 36.2` protobuf regeneration that a full two-fork rebase forces, while using the exact `components/steering.py` (`SteeringSidecarV2`, `project_subspace_steering`, `bind_steering_contract`) and Helios `core_parameters` already deployed at `aacb8a89b` / `bfa22a12a`.
- **Two commits in `hyperflare-recipes` (PR #689 commit + README commit):** Keeping the 11-file PR #689 backport as one self-contained commit and the `hyperflare-recipes/README.md` patch-table entry as a second commit guarantees the next rebase drops PR #689 by dropping one commit cleanly once upstream merges it.
- **Keep `uv.lock` and core pin unchanged at `aacb8a89b`:** Core `deploy` (`e37879247`) adds only documentation/openspec commits past `aacb8a89b`; passing `aacb8a89b27ddac72511801be83ded9f54cbf0f2` explicitly to `build.sh` avoids unnecessary `uv.lock` churn and keeps Rust/Python core parity intact.
- **No console code changes:** `~/LocalApps/vllm-env/console/` already defines `export:--steering-sidecar` in `flare_params.py`, resolves relative `~/models` paths in `flare_packages.py`, and bind-mounts `/flare-sidecar/<filename>:ro` in `launchers/docker.py` once the image schema probe sees `--steering-sidecar` in `local/flare-ignition:0.7.10-r2`.
- **`skip_specs: true` in `.openspec.yaml`:** Leaves the retired `muse_glimmer_1_5_nvfp4` capability spec (`openspec/specs/muse-glimmer-serving/spec.md`) untouched rather than rewriting a retired spec for a temporary upstream PR backport.

## Risks / Trade-offs

- [Conflict resolution drops BF16 KV default, `--draft-model`, or 1M context in `muse_glimmer/recipe.py`] → Verify with `tests/recipes/test_muse_glimmer.py` plus explicit `ignition export muse-glimmer-1.5-30b-nvfp4 --help` check in `local/flare-ignition:0.7.10-r2` confirming both `--steering-sidecar` and `--draft-model` appear and `RECIPE.context == 1_048_576` / `kv_cache_dtype.dtype == "bf16"`.
- [`build.sh` reads `FLARE_RECIPES_SRC` default `~/dev/hyperflare-recipes` rather than the worktree if unenv'd] → Pass `FLARE_RECIPES_SRC=/home/rjdollete/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr` (or build from the fast-forwarded commit SHA) and verify `docker inspect local/flare-ignition:0.7.10-r2` labels (`org.opencontainers.image.revision == aacb8a89b...`, `org.flare.recipes.revision == <new recipes sha>`).
- [Docker `/tmp` bind-mount isolation fails CPU container tests] → Mount worktree and model paths directly under `/home/rjdollete/...`, never `/tmp`.
- [Steering sidecar TOCTOU or wrong file download] → Pin Hugging Face revision `c0556d6c3e`, assert exact size `3,096,284` bytes and SHA-256 `7c825c077f3b28686b6e63b6f08de9fe8ba45c8b339bebc63b0ceace53aecd47`, and load through `local/flare-ignition:0.7.10-r2`'s `SteeringSidecarV2.load` on CPU.
- [Steered export privacy under Cobalt `USAGE_POLICY.md` §1.8] → Keep the export private on this host; publish nothing to Hugging Face, GHCR, or upstream GitHub.

## Ready-to-Run Export Plan (Follow-On Step After Operator Go-Ahead)

Do not execute during this change. After this change finishes and the operator gives the go-ahead to free GPU 0, clone the live console profile rather than editing it in place:

- **Source profile (leave untouched):** `2026-12-23 Muse Glimmer 1.5 NVFP4 v0.7.10-r1` (`id: 2026-12-23-muse-glimmer-1.5-nvfp4-v0.7.10-r1-1798047575204`, package `gb202-tp1-202612241402`, image `local/flare-ignition:0.7.10-r1`).
- **New console profile (clone of source, only two fields changed plus name/id):**
  - `profile_name`: `2026-12-26 Muse Glimmer 1.5 NVFP4 DUO v0.7.10-r2` (or operator's preferred label; keep `is_default: false` until verified)
  - `docker_image`: `local/flare-ignition:0.7.10-r2` (changed from `local/flare-ignition:0.7.10-r1`)
  - `flare_fields["export:--steering-sidecar"]`: `JMNI-Labs/Muse-Glimmer-1.5-30B-Cobalt-FLARE/steering/cobalt-muse-glimmer-lda-v2.safetensors` (changed from `""`; console bind-mounts host file read-only at `/flare-sidecar/cobalt-muse-glimmer-lda-v2.safetensors`)
  - **Carried unchanged from live profile:** `model_path: "~/models/meta-models/Muse-Glimmer-1.5-30B-NVFP4"`, `served_model_name: "Qwen3.6"`, `max_model_len: 1048576`, `max_num_seqs: 16`, `gpu_memory_utilization: 0.99`, `docker_extra_args` (`--gpus device=0`, `--ipc host`, `--shm-size 8g`, `--cpuset-cpus 0-7,16-23`), `router_healing` (`enabled: true`, `required_tool_heal: true`), `export:--draft-model: "meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant"`, `export:--prefill-chunk-size: "4096"`, `export:--mtp-draft-tokens: "15"`, `export:--speculative-token-capacity: "128"`, `export:--speculative-graph-budget: "64"`, `export:--autotune-effort: "default"`, `export:--verbose: "true"`, BF16 KV cache from recipe default, `run:--mtp-draft-tokens: "15"`, `run:--scheduler-policy: "balanced"`, `run:--kv-cache-limit: "memory"`, and no `steering_scale` override (defaults to `0.0` so steering is chosen per request).
- **Resulting export argv:**
  ```text
  --max-concurrency 16 --verbose --prefill-chunk-size 4096 --mtp-draft-tokens 15 --speculative-token-capacity 128 --speculative-graph-budget 64 --autotune-effort default --draft-model /flare-draft --steering-sidecar /flare-sidecar/cobalt-muse-glimmer-lda-v2.safetensors
  ```
- **Post-export verification checklist (run once the new core is exported and served on GPU 0):**
  1. **Capabilities & KV budget:** Compare `/v1/models` `flare` metadata against the `0.7.10-r1` build (`max_images_per_prompt`, `input_modalities`, `max_model_len == 1048576`, `max_concurrency == 16`, `core_parameters` exposing `steering_scale` default `0.0` in `[0.0, 1.0]`), and compare allocated KV pages/tokens against the live build's `43,840` pages (`5,611,520` tokens; sidecar is ~3.1 MB so page count should remain `43,840` or within 1–2 pages).
  2. **Scale `0.0` parity:** Send greedy (`temperature=0`, fixed seed) prompts with omitted `steering_scale` and explicit `steering_scale: 0.0` and verify parity with the unsteered `0.7.10-r1` baseline.
  3. **Active steering at `1.0`:** Send identical prompts at `steering_scale: 0.0` vs `steering_scale: 1.0` and confirm divergent, coherent steered output at `1.0`.
  4. **Prefix-cache isolation:** Send a shared long prefix at `steering_scale: 1.0`, then the same prefix at `steering_scale: 0.0` (and vice versa), confirming no cross-scale prefix cache bleed (outputs match cold-cache runs for each scale).
  5. **Vision:** Send a multimodal image+text prompt at both `steering_scale: 0.0` and `steering_scale: 1.0` and verify accurate image understanding without errors.
  6. **DFlash2 acceptance at `0.0` and `1.0`:** Read `/metrics` speculative acceptance counts across matched requests at `steering_scale: 0.0` and `1.0` and verify healthy multi-token DFlash2 acceptance at both scales.

## External Review

### Review Verdict

Reviewer: rad-design-reviewer

### Review Feedback

Reviewer points recorded verbatim (summarized by numbered item from the blind review):
- Point 1 (isolated single-commit cherry-pick of `2c2ef761d` onto `wt/glimmer-1-5-steering-sidecar-pr-238tlr` with zero changes to shared components, `ignition/`, `helios/`, `pyproject.toml`, or `uv.lock`) — ACCEPTED: matches the drafted Approach item 1 verbatim — serves "Recipes: backport PR #689"
- Point 2 (keep fork `bf16` KV default, `DraftModelParameters`, `draft_override`, and `context=1_048_576` in `recipe.py`, omit upstream's redundant `context` field in `bootstrap.py`, take `weights.py`/`contract.py`/`decoder.py`/`test_muse_glimmer_steering.py` verbatim) — ACCEPTED: encoded in conflict resolution and pre-build CPU verification — serves "Recipes: backport PR #689"
- Point 3 (separate documentation commit in `hyperflare-recipes/README.md` plus `flare-local-inference/README.md` Active patches entry naming PR #689 and removal on next rebase) — ACCEPTED: keeps PR #689 drop atomic on next rebase — serves "Record the patch as temporary in both README Active patches tables"
- Point 4 (explicit `build.sh aacb8a89b27ddac72511801be83ded9f54cbf0f2 <recipes-sha> 0.7.10-r2` because core `deploy` is ahead of `uv.lock`) — ACCEPTED: encoded in Approach item 2 and build task — serves "Build local/flare-ignition:0.7.10-r2"
- Point 5 (`Dockerfile` omits `--extra test`, so `pytest` is absent inside `0.7.10-r1`/`0.7.10-r2`; supply `pytest` explicitly in a GPU-less `--network none` container) — ACCEPTED: Approach item 1 and CPU test task supply `pytest` explicitly in a GPU-less `--network none` container — serves "Targeted CPU tests"
- Point 6 (verify inside unmounted GPU-less `0.7.10-r2` that `ignition export` lists `--steering-sidecar` and `--draft-model` and `SteeringSidecarV2.load` loads the Cobalt sidecar on CPU) — ACCEPTED: added `--network none`, `HF_HUB_OFFLINE=1`, and unmounted `--help` check in Approach item 2 — serves "Build local/flare-ignition:0.7.10-r2"
- Point 7 (diff ready-to-run export plan against live profile `2026-12-23-muse-glimmer-1.5-nvfp4-v0.7.10-r1-1798047575204` changing only image + sidecar, plus `/v1/models` diff; reviewer also suggested `0.5` mixed-scale check) — ACCEPTED for profile diff and `/v1/models` capability check (serves "Write the ready-to-run export plan"); REJECTED: not requested for adding a `0.5` intermediate-scale test beyond the stated `0.0` and `1.0` checks
- Points 8, 9, 10, 11, 13 (compatibility confirmations: BF16 KV / `--draft-model` / 1M context composition, DFlash2 `speculative_token_capacity=128` steering path, existing console `export:--steering-sidecar` wiring, automatic `0.7.10-r2` image schema probe, preserved 16-hex kernel toolchain key) — ACCEPTED: recorded in Approach and Decisions confirming zero console or lock edits — serves "let's move forward with the original plan"
- Point 12 (console `FLARE_FIELDS` lacks `run:--core-parameter`, so a startup default would need `extra_params`) — REJECTED: not requested — stated requirement specifies leaving `steering_scale` default at `0.0` so steering is chosen per request
- Point 14 (PR #689's `MuseGlimmerParameters.validate` requires the sidecar file on disk even for `rebuild`, matching `ergo`/`mistral5`; do not diverge from PR #689) — ACCEPTED: keep PR #689's `validate()` verbatim without diverging — serves "Recipes: backport PR #689"
- Point 15 (guard against dropping fork defaults or misstating upstream SM120 GPU qualification as fork-executed; run `test_draft_model_override_and_kv_dtype_defaults` and mark fork GPU checks unrun) — ACCEPTED: updated Approach item 3 (`README.md` explicitly states fork GPU export/serving remain unrun) and CPU test task covers `test_muse_glimmer.py` — serves "Record the patch as temporary in both README Active patches tables"
- Point 16 (atomic temp-file download, size + SHA-256 verification, atomic rename, and `0644` container-readable permissions for the Cobalt sidecar) — ACCEPTED: incorporated into Approach item 2 and sidecar staging task — serves "Download the sidecar"
- Point 17 (`--network none`, no `--gpus`, `CUDA_VISIBLE_DEVICES=""`, `HF_HUB_OFFLINE=1` container isolation; explicit `build.sh` args) — ACCEPTED: enforced in every container test and validation task — serves "Targeted CPU tests"
- Point 18 (keep `0.7.10-r2` strictly as local Docker tag with no git release tag or GHCR push; atomic PR #689 commit; `.githooks/commit-msg` trailers on core) — ACCEPTED: reflected in Approach item 4 and Hard Limits — serves "Record the patch as temporary in both README Active patches tables"
- Point 19 (`vllm-env` `anchor_flag_sets` parity catalog `anchor.json` awareness) — REJECTED: not requested — no edits to `~/LocalApps/vllm-env` are part of this change
- Point 20 (Optimal / Efficiency: pre-validate conflicts and targeted CPU tests in bind-mounted `0.7.10-r1` before `build.sh` to avoid paying multiple Rust rebuilds, and run sidecar download concurrently with `build.sh`) — ACCEPTED: structured into Approach items 1–2 and `Concurrency: graph` task dependencies — serves "Targeted CPU tests"

