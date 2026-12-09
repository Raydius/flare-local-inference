# Update fork README and TODO entries

Tier: 1 — documentation-only fix in README.md and docs/TODO.md, under 40 lines, no code or behavior change
Type: bug
External Review: Waived — Tier 1 (documentation-only update across 2 files, under 40 changed lines, no code or behavior change)

## Stated Requirements

- "is the fork's README.md up to date?"
- "Yes"

## Root Cause

silent-failure: fork documentation retained pre-rebase commit hashes, superseded upstream-tag, FlashInfer, and GitHub-workflow statements, and omitted a retired recipes-fork patch after the `v0.6.2-r1` base move and prior revision-tag workflow runs (`README.md:10`, `README.md:51`, `README.md:61`, `README.md:63`, `README.md:67`, `README.md:86`, `docs/TODO.md:92`).

## Blast Radius

1. README.md:10 — states `v0.6.2` is upstream's newest tag, which is stale (`v0.7.0`, `v0.7.1`, and `v0.7.2` now exist upstream).
2. README.md:51 — states neither `container.yml` nor `release.yml` has run on GitHub from a revision tag, whereas both passed on `v0.3.2-r1` and `v0.4.1-r1`, `container.yml` passed on `v0.5.0-r1` (`release.yml` failed its `0.0.0` baseline check because `0.5.0-r1` was committed into Cargo manifests), and `v0.6.2-r1` has no recorded run.
3. README.md:61 — cites pre-rebase recipes commit `b8e85fad` instead of `93316ef8` on recipes `deploy`.
4. README.md:63 — states Elephant-1 preparation needs the retired FlashInfer GDN head-ratio patch (`README.md:96-98`).
5. README.md:67 — cites pre-rebase core commits `8c0a33955` and `26296e2a8` instead of `b1c4eee2e` and `7c15a9e04` on `deploy`.
6. README.md:79 — cites detached tag commit `ba2938b7d` for `ModelContract.core_parameters`, which is present in base `de91bf16a`.
7. README.md:86 — cites pre-rebase recipes commit `acf461d8` instead of `285f093b` on recipes `deploy`.
8. README.md:88-105 — omits the retired recipes-fork patch for binding b12x's `speculative_decode_short_conv_kernel` getter in `gdn_recovery.py`, which is listed in the sibling `Raydius/hyperflare-recipes` README and archived under `2026-12-01-fix-gdn-short-conv-kernel-getter`.
9. docs/TODO.md:92-97 — lists running `.github/workflows/container.yml` and `.github/workflows/release.yml` from a revision tag as entirely unobserved instead of tracking the committed `0.5.0-r1` Cargo version mismatch blocking `release.yml` and the unrun `v0.6.2-r1` tag.
10. grepped '8c0a33955|26296e2a8|b8e85fad|acf461d8|Neither workflow has run|newest tag|head-ratio patch' across README.md docs/TODO.md FORK.md — no further sites.
