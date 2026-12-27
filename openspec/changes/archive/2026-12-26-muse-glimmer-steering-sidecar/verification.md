<!-- Written by /rad-verify. Archive blocks while absent or FAIL. -->
# Verification — muse-glimmer-steering-sidecar

## Verdict: PASS
Date: 2026-12-26
Tier: 2
Tree: 61ccb6fa2328fe3cd9fa888452ba067bf9630deb

## Findings
- /home/rjdollete/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr/docs/models/gemma4-and-muse.md:89-98 — verbatim upstream PR #689 prose (and matching docs/TODO.txt:422-425) cites upstream SM120 TP1 export and live flare run qualification as verified, whereas steered muse_glimmer GPU export and serving remain unrun on this fork (explicitly disambiguated in both repositories' README.md Active patches tables) (low)
  Dimension: Reviewed
- /home/rjdollete/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr/docs/model-preparation.md:231 — conflict resolution appended --steering-sidecar while keeping the pre-existing bfa22a12a context cell "262,144 (128; up to 1M)", which reflects upstream's older default rather than this fork's RECIPE.context = 1_048_576 (low)
  Dimension: Reviewed

## Post-archive GPU qualification note (2026-12-26)
- Exported and served `gb202-tp1-202612270139` on RTX PRO 6000 (SM120, 96 GB) from `local/flare-ignition` tag `0.7.10-r2` (core `aacb8a89b27ddac72511801be83ded9f54cbf0f2`, recipes `2ecfec634ec9f802076a1093abb1b924daee1f5d`): NVFP4 checkpoint, BF16 KV, 15 DFlash2 draft tokens, concurrency 16, 1,048,576 context, 103 graphs (export `41m 57s`).
- Serving state: `44,032` KV pages, `5,636,096` KV tokens, `715` snapshot slots, `22.60 GiB` loaded.
- Verified checks: `steering_scale` `0.0` matched omitted parameter on first-token top-5 logprobs (3 prompts); `1.0` shifted logprobs on all 5 harmless prompts with coherent output; router header `x-flare-steering: on` returned `x-flare-steering-applied: 1.0`; prefix cache was not reused across scales; vision answered correctly at both scales; DFlash2 at `0.0` vs `1.0` measured `1.823` vs `1.879` accepted drafts/round (`226.59` vs `225.60` tok/s over `1,449` and `1,419` rounds).
- Unrun check: no side-by-side comparison against the unsteered BF16-KV core.
