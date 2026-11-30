# Target Tips and Worktrees

Recorded on 2026-11-29 after fetching `upstream` in both clones.

## Upstream tips and prior PR head

| Repository | Remote | Ref | Commit | Subject |
| --- | --- | --- | --- | --- |
| `flare-local-inference` | `NVIDIA/hyperflare-inference` | `upstream/main` | `0a8c20f4443229d2292853f9477886911e5f00c6` | Allow speculative reasoning for grammar-constrained requests (#626) |
| `hyperflare-recipes` | `local-inference-lab/hyperflare-recipes` | `upstream/main` | `18c9055ed5d9871373c366d8c2b8e9f3070d5f3c` | Update uv.lock to FlashInfer 86c9f67a |
| `flare-local-inference` | `Raydius/hyperflare-inference` | prior `pr/muse-glimmer` head | `eebbf1dde07f11f3426ffaaa7393ab7be6fac0f7` | Add Muse Glimmer 30B NVFP4 multimodal recipe and DFlash2 speculation |

## Merge bases and saved hunk diffs

| Clone | Fork `deploy` head | Merge base with `upstream/main` | Saved restricted diff |
| --- | --- | --- | --- |
| `flare-local-inference` | `ffe7dd425f9904b21ce2c6549ee40d03efc0d902` | `9375d679` | `/home/rjdollete/models/.cache/glimmer-split/hunks/core.patch` (`git diff 9375d679..deploy -- <runtime paths>`) |
| `hyperflare-recipes` | `0ba1b1be2269ab1efef188fd66dc514111a97df8` | `72498d4a` | `/home/rjdollete/models/.cache/glimmer-split/hunks/recipes.patch` (`git diff 72498d4a..deploy -- <recipe paths>`) |

## Worktrees under `/home/rjdollete/models/.cache/glimmer-split/`

- `core`: branch `pr/muse-glimmer` reset to `0a8c20f4443229d2292853f9477886911e5f00c6`
- `core-base`: detached at `0a8c20f4443229d2292853f9477886911e5f00c6`
- `recipes`: branch `pr/muse-glimmer-nvfp4` cut at `18c9055ed5d9871373c366d8c2b8e9f3070d5f3c`
- `recipes-base`: detached at `18c9055ed5d9871373c366d8c2b8e9f3070d5f3c`
