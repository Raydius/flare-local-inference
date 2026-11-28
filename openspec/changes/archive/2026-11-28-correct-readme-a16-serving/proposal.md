# Correct the README's statement that the fork serves Qwen3.8 Flash Next DFlash2 with A16 decode off

Tier: 1 — one sentence of one documentation file changes; no code, behavior or procedure changes
Type: feature
External Review: Waived — Tier 1 (one documentation sentence)

## Stated Requirements

- "I use A16" — the operator's answer to which of two README statements is true: README.md:61 (the serving package uses A16 decode) or README.md:104 (the fork serves that path with A16 decode off).

## Why

The DFlash2 qualification tools entry ends its A16 measurement with "so the fork serves that path with A16 decode off". The operator's serving profile `2026-11-26 Flare v0.3.2-r2` and its duplicate on the fork image set `force_moe_decode_a16`, so the sentence misstates how the fork serves. The measurement itself stays as recorded.

## Blast Radius

1. README.md:104 — the only sentence saying the fork serves with A16 decode off.
2. README.md:61 — `patch/07` names the serving package's A16 decode; unchanged.
3. grepped `decode off` in the recipes fork's DFlash2 paths results README (line 112) — the measurement's own recommendation, a record of that result; unchanged.
