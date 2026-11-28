# Tasks

- [x] 1. In README.md:104, replace "so the fork serves that path with A16 decode off" with a statement that the fork's serving profile keeps A16 decode on, leaving the measured figures unchanged. Done-when: `grep -c "A16 decode off" README.md` prints 0 and the four throughput figures (555.9, 518.7, 1,231.2, 1,152.0) are still on that line.
  evidence: README.md:104 — "with non-overlapping ranges over three trials each; the fork's serving profile keeps A16 decode on despite that throughput cost." | grep -c "A16 decode off" README.md — 0 | each of 555.9, 518.7, 1,231.2, 1,152.0 still on README.md:104 | git diff --stat — README.md, 1 insertion, 1 deletion
  discovery: the verify peer review read "keeps A16 decode on" right after a measured slowdown as a non sequitur; the sentence now says "despite that throughput cost", and states no reason, since none is recorded — fixed
