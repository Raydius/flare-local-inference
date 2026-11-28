# Verification — correct-readme-a16-serving

## Verdict: PASS-WITH-FINDINGS

## Evidence audited
- [1. In README.md:104, replace "so the fork serves that path with A16 de] — README.md:104 — "with non-overlapping ranges over three trials each; the fork's serving profile keeps A16 decode on despite that throughput cost."

Re-checked: `grep -c "A16 decode off" README.md` prints 0, and 555.9, 518.7, 1,231.2 and 1,152.0 are each still on README.md:104. Faithful: "I use A16" is delivered by the one changed sentence, and the diff holds no other change. Tier check: clean, one file, 1 insertion and 1 deletion.

## Code review
Review standard: 001ce8ddb3cf5aa072e28e2cc5bbab28ff39cdc0
Peer part: path=README.md part=1/1 blob=14b85addb62d7a7b1c4e63b8946e0810f93391ed status=returned reason=one changed sentence, unchanged text of the line elided
Peer coverage: complete
Quorum: achieved (tier 1, weight 3 of 3 required)
Certainty: 0.85
Caller Agreement: 0.6
Sources: claude-haiku-5-5 ok 0.85; qLLM ok 0.9; gemini-flash-lite-latest ok 0.3; deepseek-flash ok 0.8

## Findings

All low (documentation; no reachable failure).

- CONFIRMED low — README.md:104 stated the serving choice right after a measured slowdown with no connective, which read as a non sequitur. Fixed: it now says "despite that throughput cost".
  Dimension: Reviewed
- low — the README records no reason for keeping A16 decode on; the reason is the operator's, and the text states the fact only.
  Dimension: Reviewed
The fix postdates the peer call; README.md now hashes to e967ddd923dde353b49d633dbbccc917e072e3a8.
