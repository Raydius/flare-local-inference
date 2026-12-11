# Handoff — pr-qwen38-yarn-dflash2

Cut and open a recipes-only upstream PR branch `pr/qwen38-yarn-dflash2` on `local-inference-lab/hyperflare-recipes` `main` lifting PR #164's 262,144-token DFlash2 rejection for YaRN-scaled `qwen38` checkpoints.

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Stage and workspace state

- **Change:** `pr-qwen38-yarn-dflash2` (`openspec/changes/pr-qwen38-yarn-dflash2/`, Tier 2 feature, 4/4 planning artifacts complete, `radflow-lint` clean, `openspec validate --strict` passed, 0/5 tasks started).
- **Core repo:** `/home/rjdollete/dev/flare-local-inference` on `deploy` (`a2aac8cc`); only `openspec/changes/pr-qwen38-yarn-dflash2/` is untracked.
- **Recipes repo:** `/home/rjdollete/dev/hyperflare-recipes` on `deploy` (`549e992e`, clean). Remote `origin` pushes to `Raydius/hyperflare-recipes`; `upstream` push is disabled. Last fetched `upstream/main` is `4777ba3b` (`uv.lock` untracked upstream; `docs/design-review.md` SHA-256 prefix `0a4a`) — re-fetch and recheck digest before cutting worktrees.

## Environment and contribution constraints

- **Do not stop GPU 0:** GPU 0 (`RTX PRO 6000`) serves live Flare core `gb202-tp1-202612100716` (`local-inference-lab/Qwen3.8-Flash-Next-NVFP4-MXFP8-CSF-QAD` + pinned `incoai/Qwen3.8-Flash-Next-DFlash2`, 2× YaRN, `--served-model-name Qwen3.6`, no steering sidecar).
- **GPU 1 test harness:** Run CUDA tests on spare GPU 1 (`RTX 5060 Ti`, SM120, `--gpus '"device=1"'`) inside `local/flare-ignition` tag `0.7.3-r1` (`--entrypoint bash`, mounting `/home/rjdollete/dev/flare-local-inference/.venv/lib/python3.12/site-packages` at `/host-site` appended to `sys.path` for `pytest`; host `.venv` lacks `_flashinfer_device_constants`).
- **PR metadata & evidence:** Four-part commit/PR body (`repo-prose/SKILL.md`), `Signed-off-by: Ray Dollete <ray@raydollete.com>`, `Design-Signed-Off-By: <reviewer>; design-review=<digest>` passing `.githooks/commit-msg`, and `Discord: djRadRacer` (verified from Raydius PRs #109/#119). Attribute GPU unit tests to the PR branch commit on `RTX 5060 Ti`, and attribute fork `v0.7.3-r1` served results (`hyperflare-recipes/qualify/results/v0.7.3-r1/qwen-yarn2-live/`) explicitly to core `gb202-tp1-202612100716`, disclosing unrun branch export/serving, SM103, SM121, TP>1, and native-262k A/B.

## Resume prompt

```
/rad-apply pr-qwen38-yarn-dflash2

Read openspec/changes/pr-qwen38-yarn-dflash2/handoff.md first (and recheck git/upstream freshness before acting), then implement Tasks 1.1–3.1 in /home/rjdollete/dev/flare-local-inference without stopping Flare on GPU 0.
```
