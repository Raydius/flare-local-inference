# Bring the README's rope-scaling entries up to date with the attention factor and the reworked PR #212

Tier: 1 — one documentation file changes; no code, behavior or procedure changes
Type: feature
External Review: Waived — Tier 1 (one documentation file)

## Stated Requirements

- "Is readme still up to date?"
- "Do it in that order" — push the recipes fork's two unpushed `deploy` commits, then rewrite the four stale README entries.

## Why

Four README entries describe the fork's rope scaling as it was before 2026-11-27.

- The `patch/06` and `patch/07` entries say each patch is needed until PR #212 merges, but #212 no longer carries the alias, `RopeScaling` or `--rope-parameters`.
- The `patch/06` entry calls the interpolation frequency-only; the recipes fork's `87c08409` applies the YaRN attention factor.
- The `patch/07` entry says no request past 262,144 tokens was sent to a flag-scaled core; one now passes passkey retrieval at 1,000,000 tokens.
- The DFlash2 qualification tools entry describes `long_context_passkey.py` as passkey-only; it also runs variable tracking and pairs summaries.

## Blast Radius

1. README.md:58 — `patch/06` "What it does".
2. README.md:59 — `patch/06` "Still needed".
3. README.md:61 — `patch/07` "What it does".
4. README.md:62 — `patch/07` "Still needed".
5. README.md:104 — DFlash2 qualification tools, the `long_context_passkey.py` sentence.
6. grepped `git -C ~/dev/hyperflare-recipes log --oneline origin/deploy -2` — `96e21548` and `87c08409` on the pushed fork `deploy`, the commits the rewritten entries cite.
