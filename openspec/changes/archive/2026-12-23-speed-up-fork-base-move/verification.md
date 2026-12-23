<!-- Written by /rad-verify. Archive blocks while absent or FAIL. -->
# Verification — speed-up-fork-base-move

## Verdict: PASS
Date: 2026-12-23
Tier: 2

## Findings
Blocking: none. The first audit round after the Muse Spark requirement failed on a comparison that could pass without being made; the repair passed the second round. Low advisories, with no change made:

- `scripts/fork/replay_check.sh:49` — an old tip given as the new base, or an old base inside the old stack, is not refused; on this move's commits every such call tried still exits 1 or 2.
  Dimension: Reviewed
- `scripts/fork/fork_line_survival.py:98` — a `.rs` or `.py` file with a NUL byte ends in a traceback with exit 1, not 2.
  Dimension: Reviewed
- `scripts/fork/fork_line_survival.py:79` — a lost Rust `type` alias or `macro_rules!` definition appears only in the per-file count.
  Dimension: Reviewed
- `scripts/fork/gate.sh` — a recipe named outside a test function lists every test of that file as NOT RUN when it is excepted.
  Dimension: Reviewed
- `scripts/fork/gate.sh` — `upstream` mode does not check that the base commits are ancestors of the gated commits.
  Dimension: Reviewed

Not run: the real Helios test compile, a complete gate and a complete upstream rerun; `docs/TODO.md` records them.
