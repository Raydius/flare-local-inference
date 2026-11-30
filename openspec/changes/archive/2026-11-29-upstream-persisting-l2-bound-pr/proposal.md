# Open an upstream PR that bounds a core's persisting L2 cache limit by the serving device

Tier: 2
Type: bug

## Stated Requirements

- "Help me create a PR for this change."
- "It shoudl call out the 5060 ti that it is tested on"
- "describe that it would be necessary for other Blackwell cards with L2 cache 32MB or smaller, listing the applicable cards above."
- "I thought I already have Elephant-1 as the test"

## Why

Upstream `flare run` fails at `cuCtxSetLimit` when a core exported on an RTX PRO 6000 is loaded on an RTX 5060 Ti.
The fork has carried the fix since 2026-11-16 and has never offered it upstream; upstream `main` (`59adc480f`, fetched 2026-11-29) is still unfixed.

## What Changes

- A PR branch on upstream `main` carries the fork's two L2 commits as one commit: the bound, its unit tests, and the one-sentence design-document change.
- The code the branch carries is loaded on the RTX 5060 Ti before the PR opens: an unpatched upstream `flare` and the branch's `flare` load the same Elephant-1 core, exported earlier on the RTX PRO 6000.
- The PR description names the RTX 5060 Ti as the tested card and lists the other Blackwell cards with 32 MB of L2 or less as expected to need the bound, each with a cited L2 size.
- The fork's patch note for the bound gains the PR link and the commit ids that are on the branch today.
- The fork's `docs/TODO.md` entry for the unrun load is narrowed to the paths the load did not take.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `upstream-contribution-branch`: gains two requirements: a hardware applicability claim separates observed devices from expected ones with a source per device, and a hardware test claim is about a binary built from the branch.

## Impact

- Upstream repository `NVIDIA/hyperflare-inference`: one new pull request from `Raydius:pr/persisting-l2-bound`.
- Fork files: `README.md`, `docs/TODO.md`; no fork code changes, the bound is carried as it runs today.
- Hosts: GPU 1 (RTX 5060 Ti) on ProArt for two short loads; GPU 0 is not used.

## Root Cause

missing-edge-case: Helios admits a core by compute capability and then replays every context limit the core recorded at export, and one of the seven limits, the persisting L2 cache size, has a maximum that differs between devices of one compute capability, so the replay is rejected on a device with a smaller L2 cache (upstream `helios/src/runtime_core/mod.rs:428-432` and `:1650-1654`; the fork's bound is `helios/src/runtime_core/mod.rs:111`).

## Blast Radius

1. helios/src/runtime_core/mod.rs:111 — `apply_context_limits`, the bound every limit replay goes through; carried to the PR branch unchanged
2. helios/src/runtime_core/mod.rs:130 — `apply_driver_context_limits`, the driver query for the device maximum; carried
3. helios/src/runtime_core/mod.rs:817 — retained primary context call site, passes the device; carried
4. helios/src/runtime_core/mod.rs:831 — worker and compute context call sites of a persistent-worker partition; carried
5. helios/src/runtime_core/mod.rs:1696 — `apply_context_settings`, takes the device for the query; carried
6. helios/src/runtime_core/mod.rs:1721 — unit tests of the bound; carried
7. docs/runtime-core-design.md:618 — the sentence stating the bound; carried
8. README.md:68 — the fork's patch note: stale commit id `9efef537`, "no PR yet"
9. README.md:39 — the RTX 5060 Ti section's "not qualified on this base" line
10. docs/TODO.md:9 — the unrun load check this change runs on one path
11. grepped `context_limit)` across `upstream/main:helios/src` — two set sites, upstream lines 431 and 1653 of `helios/src/runtime_core/mod.rs`; no further sites
12. grepped `context_create` across `upstream/main:helios/src` — `cuda.rs`, `execution/transport.rs` and `offload/transfer.rs` create contexts with flags 0 and replay no recorded limits; no further sites
13. grepped `PERSISTING_L2|persisting_l2|MAX_PERSISTING` across `upstream/main:helios/src` — no hits; upstream has no bound
14. openspec/lessons.md:66 — `judge-a-patch-against-what-upstream-added-not-what-it-lacks` consulted: items 11 and 12 enumerate upstream's own limit sites at the PR base
