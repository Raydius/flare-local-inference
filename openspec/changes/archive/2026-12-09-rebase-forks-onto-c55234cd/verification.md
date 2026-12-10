<!-- Written by /rad-verify. Archive blocks while absent or FAIL. -->
# Verification — rebase-forks-onto-c55234cd

## Verdict: PASS
Date: 2026-12-09
Tier: 3
Review standard: 54473a213ce19717bed2472778f1a34b97d3d279
Auditor: rad-verify-auditor (conversation fb5ea7c4-15bd-42df-93f4-bbc7dd98e0d4)
REVIEW_SWEEP: complete

## Findings
none

## Advisory lows
- `ignition/registry.py:638-650` — When `resolve(directory, recipe_name=name)` selects an overlay-declaring checkpoint through the fallback path in `_supporting` (`ignition/registry.py:295-298`) for a local directory that lacks `overlay.manifest`, `check_overlay(..., manifest=None, complete=False, require_carrier_size=True)` returns `(resolved, 0)` (`ignition/preparation/checkpoint.py:535-538`). `_replacement` (`ignition/registry.py:396-404`) then scales `stored_bytes`, `device_bytes`, `scale_compressed_device_bytes`, `mapped_host_bytes`, and `expansion_bytes` to zero instead of sizing from local safetensors files or falling back to `qualified.stored_bytes`. Avoided today because no registered recipe in `hyperflare-recipes` declares a `CheckpointOverlay`.
- `/home/rjdollete/dev/hyperflare-recipes.worktrees/rebase-forks-onto-c55234cd/README.md:49-56` — The recipes fork's qualification summary still reports the pre-`2753ae1a` step-9 gate count (`5,995 passed`, `4,689 skipped` from image `3b64b4fd-79489930`) as the count for the final commit pair (`8d72d5e4` / `505b80dc`) and states that no cores were exported or served on `v0.7.3-r1`. Recipes commit `2753ae1a` ran 198 targeted CPU tests across four test files plus a CPU planning check and the operator's RTX PRO 6000 export and HTTP 200 live serve (`gb202-tp1-202612100458`), not a full step-9 `pytest tests -q` rerun in `local/flare-ignition:0.7.3-r1`, and `verdicts.txt` has no 14th probe section for the added patch row (`README.md:74`). Grep confirms no other test in `hyperflare-recipes/tests/` asserts the removed draft-limit checks.
- `docs/TODO.md:25-32` — The open export checklist item states that the move to `86018cf1` / `8ce927aa` ran no export for the Qwen profile, Muse Glimmer, or Elephant-1; the operator has since exported and served the Qwen3.8 524,288-token YaRN + DFlash2 + steering profile (`gb202-tp1-202612100458`) on `local/flare-ignition:0.7.3-r1`, leaving Muse Glimmer and Elephant-1 unexported.
- `flare-cli/Cargo.toml:3` — The six release Cargo manifests and lockfiles (`flare-cli/Cargo.{toml,lock}`, `flare-winui/bridge/Cargo.{toml,lock}`, `flare-winui/launcher/Cargo.{toml,lock}`) still carry pre-existing committed version `0.5.0-r1` from `deploy` (`947bf837`), already tracked in `docs/TODO.md:155-162`; pushing tag `v0.7.3-r1` before resetting them to `0.0.0` will fail `.github/workflows/release.yml:57` (`scripts/set_release_version.py --check 0.0.0`).
- `.github/workflows/container.yml:3` — Header comment still references `docs/container.md`, which upstream deleted and commit `4a42298e` re-homed into `docs/packaging-and-release.md`.
- `openspec/changes/rebase-forks-onto-c55234cd/tasks.md:51` — `radflow-lint --tier-check` exits 1 with one non-blocking citation-grammar warning on task 2.3's first `evidence:` line (`path-shaped evidence parsed to no tokens`).
- `openspec/changes/rebase-forks-onto-c55234cd/design.md:42` — Design section D9 still names `0.7.2-r1` / `v0.7.2-r1` from before re-freeze #2; all repository documentation (`README.md`, `FORK.md`, `docs/TODO.md`, and `hyperflare-recipes/README.md`) correctly names `v0.7.3-r1`.
