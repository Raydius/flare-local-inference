# Verification — refresh-readme-yarn-attention-factor

## Verdict: PASS-WITH-FINDINGS

## Evidence audited
- [1. Push the recipes fork's `deploy` commits `87c08409` and `96e21548` ] — openspec/changes/refresh-readme-yarn-attention-factor/tasks.md:4 — "evidence: `git push origin deploy` in ~/dev/hyperflare-recipes — 15ba64a9..96e21548 deploy -> deploy"
- [2. Rewrite the README's `patch/06` and `patch/07` entries and the `lon] — README.md:58 — "The recipes fork's `87c08409` multiplies the scaled cos and sin tables by YaRN's attention factor, `0.1 ln(factor) + 1` (1.1386 at factor 4)"

Box 1 was re-checked: `git -C ~/dev/hyperflare-recipes rev-parse --short origin/deploy` prints `96e21548`, and `git ls-tree origin/deploy qualify/results/yarn-config/` lists six files, `fork-serving-passkey.json` among them. Box 2's cited facts were re-checked: `87c08409` multiplies both tables by `0.1 * math.log(scaling.factor) + 1.0` in `hyperflare_recipes/recipes/qwen38/attention.py`; the recipes fork's preparation identity hashes every recipe source file (line 243 of its Qwen3.8 bootstrap module); the console-served instance reports `max_model_len` 1048576 and `max_concurrency` 8; both PR links answer HTTP 200. The done-when grep prints only README.md:83, the dense Qwen3.8 27B entry.

Faithful: "Is readme still up to date?" and "Do it in that order" map to box 1 (push first) and box 2 (README second); every hunk of the README diff sits in the five lines the proposal's Blast Radius names. Tier check: clean, one file, 5 insertions and 5 deletions.

## Code review
Review standard: 001ce8ddb3cf5aa072e28e2cc5bbab28ff39cdc0
Peer part: path=README.md part=1/1 blob=37fdf222b9f22035225076ad1154184612da9288 status=returned reason=diff under the part cap
Peer coverage: complete
Quorum: achieved (tier 2, weight 4 of 3 required)
Certainty: 0.8
Caller Agreement: 0.3
Sources: claude-haiku-5-5 ok 0.8; qLLM ok 0.6; gemini-flash-lite-latest ok 0.2; deepseek-flash ok 0.1; claude-sonnet-5-5 ok 0.8
Peer note: the call carried every changed sentence in full and elided unchanged sentences of README.md:104 with `...`.

## Findings

All low (documentation; no reachable failure).

- CONFIRMED low — README.md:59 did not say the upstream replacement keeps the attention factor. Fixed: it now says "attention factor included".
  Dimension: Reviewed
- CONFIRMED low — README.md:62 named "the model card's YaRN block" without its location. Fixed: it now names the checkpoint's `config.json` and the `rope_parameters` block.
  Dimension: Reviewed
- CONFIRMED low — README.md:61 says the serving package uses A16 decode; README.md:104 says the fork serves the DFlash2 path with A16 decode off. Declined in tasks.md: both sentences predate this change, and README.md:104 states the operator's serving choice.
  Dimension: Reviewed
- PLAUSIBLE low — README.md:58's parity claim names no test. The test is `test_rotary_tables_interpolate_declared_rope_scaling` in the recipes fork; recorded only.
  Dimension: Reviewed
- low — undefined abbreviations (A16, MXFP8, DFlash2) are the page's existing vocabulary; recorded only.
  Dimension: Reviewed

## Checked, not a defect

- "patch/07 is dated 2026-10-22 but cites a 2026-11-28 package": README.md:60 gives the date the patch was added, not the date of its evidence.
- "serves a 1,048,576-token context overstates the evidence": README.md:61 states the served context, which `/v1/models` reports, and separately says generation quality past 262,144 tokens is not measured.
- "the factor may not survive upstream replacement": hyperflare-recipes#68 takes the factor from `ROPE_INIT_FUNCTIONS["yarn"]`, as README.md:59 now says.

The two fixes postdate the peer call; blob 37fdf222 is what the peers received, and README.md now hashes to 49847f1a.
