# Design — split-muse-glimmer-pr

## Approach

The practice followed is upstream's own: the repository-split triage on PR #229 (2026-11-24), the `AGENTS.md` contract rules of both repositories, and the boundary test `tests/preparation/test_core_boundary.py`. Nothing here is a new mechanism of the fork's.

### Branches and worktrees

- Both upstream tips are fetched and recorded once (task 1.1); every later step names those two commits.
- Runtime branch `pr/muse-glimmer` is rebuilt on the core tip in a worktree under `~/models/.cache/glimmer-split/core`.
- Recipes branch `pr/muse-glimmer-nvfp4` is cut on the recipes tip in a worktree under `~/models/.cache/glimmer-split/recipes`.
- A pristine worktree of each tip sits beside them for the baseline comparison.
- `deploy` in both forks changes only in this change directory and `README.md`.

### Runtime PR (rewrite of PR #229)

| File | Change |
| --- | --- |
| `helios/proto/runtime_core.proto` | `MUSE_GLIMMER_IMAGE_PREPARATION = 11`, `MuseGlimmerImageSettings` as `ImageSettings` member 11, `WINDOWED_IMAGE_LAYOUT = 11` |
| `ignition/preparation/runtime_core_pb2.py` | regenerated from the merged schema, never hand-merged |
| `helios/src/model/contract.rs` | `ImageLayoutKind::Windowed = 11`, `ImagePreparationKind::MuseGlimmer = 11`, re-authored on upstream's v0.5.0 text |
| `helios/src/frontend/images/packing.rs` | the packer and explicit `tensor_layout` arms match on `Windowed`; no arm reads `image_preparation`; the fork's `Bracketed` additions are removed |
| `helios/src/model/prompt.rs` | a `Windowed` arm routing to the bracketed prompt expansion, re-authored on upstream's v0.5.0 text |
| `helios/src/frontend/images/record.rs` | the reader branches on the version byte and reads `\x01` as a record with empty window data; the writer is carried and writes `\x02` |
| `helios/src/frontend/images/conditioned.rs` | cached window data is compared by value with the plan computed from the geometry; the plan loop in `muse_glimmer.rs` becomes one function with two callers |
| `helios/src/frontend/images/muse_glimmer.rs`, `mod.rs`, `resize.rs`, `patch_merge.rs`, the six profile files with a `ProcessedImages` literal, `helios/src/model/tests.rs` | carried from `deploy`, Glimmer's hunks only; `model/tests.rs` is re-authored on upstream's v0.5.0 text and the packing test fixture drops the fork-only `history_drafts` and `speculative_proposal_source` fields |
| `helios/src/runtime_core/describe.rs`, `protobuf.rs` | carried, with a wire round-trip test for profile 11 beside upstream's for profile 10 |
| `ignition/preparation/frontend.py` | the `muse_glimmer` image-settings check, carried |
| `helios/tests/fixtures/templates/muse_glimmer_nvfp4/` | carried |

Left out of the runtime PR: `ignition/preparation/quantization.py` (moves to recipes), `FrontendContract.block_end_marker` and request spans (Elephant-1), `--recipe`, the L2 bound (PR #622), the serving flags.

`Windowed` is named for what the layout is: bracketed image tokens whose patches arrive in window order with window lengths and a reverse index. A second windowed encoder could declare it without naming Glimmer.

### Recipes PR (new)

| File under `hyperflare_recipes/` | Change |
| --- | --- |
| `recipes/muse_glimmer_nvfp4/` | carried; contract declares `WINDOWED_IMAGE_LAYOUT`; `MuseGlimmerParameters` drops the `draft_model` group and `prepare` always downloads the pinned drafter |
| `recipes/muse_glimmer_nvfp4/bootstrap.py` | `context` defaults from `RECIPE.context`; the other two already derive from `RECIPE.parameters` |
| `recipes/muse_glimmer_nvfp4/decoder.py` | the `auxiliary` declaration stays, with a comment naming its two readers in the shared components |
| `recipes/muse_glimmer_nvfp4/draft_config.py` | the private class stays: the shared reader requires a unit output transform, as it does for Muse Spark's private class |
| `recipes/muse_glimmer_nvfp4/config.py` | the loader checks 4-bit group-16 `input_activations` before the layer map is built |
| `recipes/muse_glimmer_nvfp4/recipe.py` and the doc section | sampling defaults stated as the recipe's own choice |
| `components/modelopt.py` (new) | `matches_pattern` and `modelopt_nvfp4_layers`, moved from the core and checking weights only; `recipes/gemma4/config.py` is the second caller and upstream's Gemma 4 fixtures stay unedited |
| `recipes/muse_spark/contract.py`, `frontend.py` | the optional `vision=`, `frontend=`, `patch=` arguments |
| `recipes/__init__.py`, `pyproject.toml` | registration and the assets line; the lock is upstream's, untouched |
| `reference/muse_glimmer.py`, `tests/recipes/muse_glimmer_nvfp4/`, `tests/frontend/test_muse_glimmer.py`, `tests/preparation/test_quantization.py`, `docs/` | carried; the parser test imports from the new module; `test_draft_weights.py` inlines its shape table; `docs/TODO.txt` keeps the entry that folds Glimmer's attention onto Spark's |
| shared tests (`tests/cli/test_models.py`, `test_planning.py`, `test_draft_checkpoints.py`, `tests/preparation/test_frontend_metadata.py`, `tests/recipes/test_vision_scratch.py`) | Glimmer's lines re-authored on upstream's text; the `--draft-model` cases stay on the fork |

Glimmer keeps its own `attention.py`. Removing it means moving Muse Spark's attention to per-call metadata first, which rewrites an upstream-owned recipe; the PR body says so and points at the TODO entry.

No hunk of the shared `components/` files travels. The fork's changes there serve DSpark, Elephant-1, YaRN and the retired first-party drafter. The z-lab drafter runs on upstream's shared DFlash2 code as it stands, including the `bmm` form of the candidate selector.

Hunks are cut from each fork's merge base (`9375d679` core, `72498d4a` recipes), never from `upstream/main..deploy`, which also holds upstream's newer work in reverse.

### Alias

The PR recipe registers `muse-glimmer-30b-w4a4`. Upstream has no written alias rule; its catalog shows the practice: where two checkpoints of one model exist, the NVIDIA-published one holds the plain alias and the other adds a suffix for what distinguishes it. Both Glimmer repositories end in `NVFP4`, so the suffix names the el8 checkpoint's 4-bit weights and activations. PR #192 keeps `muse-glimmer-30b-nvfp4`, and the two PRs no longer conflict in `tests/cli/test_models.py`. The served model name stays `Muse-Glimmer-30B`; the body says a maintainer may prefer another suffix.

### Authorship gate (v0.5.0 principle 14)

Upstream widened principle 14 of `docs/design-review.md` on 2026-11-29 (core `44f59df5`, recipes `cd289546`) from Claude Opus 5.5 alone to Claude Opus, Fable, Sonnet and Haiku, barring their authorship of low-level CUDA kernels and changes to projection packing, fused arithmetic, stream overlap and scratch aliasing in optimized model paths, including generated changes incorporated through another contributor or agent.

The runtime PR touches only the Protobuf schema and Helios image frontend, which principle 14 permits. In the recipes fork, `attention.py`, `decoder.py` and `vision.py` carried `Co-Authored-By` and `Design-Signed-Off-By` trailers from Claude Fable 5.1, Fable 5.2 and Opus 5.5 (recorded in `evidence/authorship.md` by task 1.1). Per the operator's decision, rather than asking on PR #229 for an exception, Gemini-4-Carbon revisits and re-authors `attention.py`, `decoder.py` and `vision.py` from upstream's non-Claude `muse_spark/` and `components/` modules and the checkpoint's canonical architecture (without incorporating Claude-generated optimization code) before CPU baseline and GPU verification run.

### Order and linking

1. The runtime PR is pushed first; the recipes PR body names it as a prerequisite and the runtime PR body links back.
2. The recipes PR does not change `pyproject.toml`'s Ignition source or `uv.lock`: upstream's lock follows `main`, and the runtime commit exists there only after the merge.

### Evidence run

- CPU: the same pytest and cargo selections on each branch and its pristine base; `comm` of failures shows nothing only on the branch. Each scope stays under 14 GiB.
- The export is the first run of Glimmer on upstream's current speculation code (`parallel_draft.py`), its `bmm` selector, its v0.5.0 FlashInfer lock (`86c9f67a`), and the Gemini-4-Carbon `attention.py`, `decoder.py` and `vision.py` modules. A failure there is a finding to fix on the branch, not a retry.
- GPU: one local, unpushed commit on a `test/glimmer-split` recipes branch pins the lock at the runtime PR head, because `build.sh` refuses a recipes ref whose lock names another core. The image is built from those two refs with upstream's FlashInfer lock.
- One console-launched export at 16 sequences by alias, then one text request, one image request, and passkey retrieval at 1M tokens at depths 0.1, 0.5 and 0.9, all in one GPU 0 window.
- Both PR bodies name the image, the two commits and the core id, and list what did not run.

### Fork after the PRs

`deploy` keeps `Bracketed` plus the preparation check and its served core. It takes the upstream form when a base move brings the merged PRs in, and the Glimmer core is re-exported then.

## External Review

### Peer Review Verdict

Quorum: achieved (weight 5/3, escalated to tier 2)
Certainty: 0.9166666666666666
Caller Agreement: 0.95
Arbiter: ok
Sources:
- anthropic-rpa-claude-haiku-5-5 (claude-haiku-5-5) — ok, agreement 0.95
- google-gemini-models-gemini-flash-lite-latest (models/gemini-flash-lite-latest) — ok, agreement 0.85
- anthropic-rpa-claude-sonnet-5-5 (claude-sonnet-5-5) — ok, agreement 0.95

### Review Feedback

Consensus feedback recorded verbatim:
- "Structure into two PRs: a runtime PR first containing generic changes (Protobuf schema additions including a new model-neutral ImageLayoutKind for window ordering, generated modules, native frontend, and cache validation updates)" — ACCEPTED: the runtime PR is pushed first and the layout kind is named `Windowed`, not after the model — serves "what would need to be PR'd"
- "followed by a recipes PR that pins the runtime commit in its lock file and cross-links to the runtime PR" — REJECTED: upstream's lock follows `main` and the runtime commit is not on it before the merge; the pin lives in a local test commit and the PR bodies cross-link
- "Adopt a value-comparison check for cached window data and move the ModelOpt NVFP4 parser to the recipes repo." — ACCEPTED: both are in the tables above — serves "what would need to be PR'd"
- "Push back on deleting the model's custom attention module to refactor sibling Muse Spark, and leave the alias collision decision to maintainers." — ACCEPTED: Glimmer keeps `attention.py`; per the operator's subsequent alias decision, the PR recipe registers `muse-glimmer-30b-w4a4` and notes a maintainer may name another suffix — serves "what would need to be PR'd"
- "For evidence, run a single two-hour export and serve (text and image requests at 16 concurrent sequences) on the target GPU using an image built from the PR heads, isolating all fork-only features." — ACCEPTED: one window, with the 1M passkey cells added — serves "export/run Glimmer with 1M context as I have it configured"

## Bomb-squad findings

- recipes `hyperflare_recipes/recipes/muse_glimmer_nvfp4/decoder.py:104` — deleting `auxiliary` breaks drafting: upstream the shared `paged_generation` (line 63) and `parallel_draft` (line 125) components read it — fixed: 2.2 — serves "what would need to be PR'd"
- recipes upstream `hyperflare_recipes/components/dflash2_geometry.py:71` — the shared draft reader rejects Glimmer's output transform (0.196, softcap 20) — fixed: 2.2 keeps the private class — serves "what would need to be PR'd"
- ignition/preparation/quantization.py:32 — the fork parser requires `input_activations`, which rejects Gemma 4's weights-only groups and contradicts the main spec — fixed: 2.3 on the PR branch; `deploy` takes it at its base move — serves "what would need to be PR'd"
- openspec/changes/split-muse-glimmer-pr/proposal.md:1 — diffs taken as `upstream/main..deploy` include upstream's newer work reversed; Glimmer has never run on upstream's rewritten `parallel_draft.py` — fixed: 1.1 cuts from the merge bases and 4.2 treats the export as a first run — serves "export/run Glimmer with 1M context as I have it configured"
- helios/src/frontend/images/packing.rs:643 — the test fixture sets two `ModelConfig` fields upstream lacks — fixed: 3.1 — serves "what would need to be PR'd"
- helios/src/frontend/images/patch_merge.rs:1 — ten runtime files outside the first blast radius must travel (six literal sites, `patch_merge.rs`, `resize.rs`, `model/tests.rs`, `model/prompt.rs`) — fixed: 3.1 and proposal entries 26 to 30 — serves "what would need to be PR'd"
- recipes `tests/recipes/muse_glimmer_nvfp4/test_draft_weights.py:17` — imports the fork-only `reference.qwen38_dflash2` — fixed: 2.4 inlines the shape table — serves "what would need to be PR'd"
- recipes `hyperflare_recipes/recipes/muse_glimmer_nvfp4/recipe.py:14` — `DraftModelParameters` at three lines and two shared tests — fixed: 2.1 removes the group; the tests stay on the fork — serves "what would need to be PR'd"
- recipes `tests/preparation/test_quantization.py:9` — imports the parser from the core and asserts the weights-only rejection — fixed: 2.3 — serves "what would need to be PR'd"
- recipes `hyperflare_recipes/recipes/muse_glimmer_nvfp4/frontend.py:18` — the recipe cannot import until the runtime PR merges and the lock moves — fixed: 5.1 states the order in both bodies — serves "what would need to be PR'd"
- recipes `tests/cli/test_models.py:25` — shared tests and docs mix Glimmer lines with fork-only lines — fixed: 2.4 re-authors them — serves "what would need to be PR'd"
- helios/src/model/prompt.rs:53 — prompt expansion needs an arm for the new layout kind — fixed: 3.2 — serves "what would need to be PR'd"
- helios/src/frontend/images/packing.rs:30 — `tensor_layout` ends in a wildcard, so missing `Windowed` arms compile; the fork's `Bracketed` additions must go — fixed: 3.2 — serves "what would need to be PR'd"
- helios/src/model/contract.rs:413 — nothing checks that preparation and layout agree — declined: not requested; a mismatched core is already refused at load by `tensor_layout`
- recipes `hyperflare_recipes/components/dflash2.py:1` — the fork's hunks serve the retired first-party drafter and DSpark; Glimmer needs none, nor the selector lowering — fixed: 2.1 carries nothing from `components/` — serves "what would need to be PR'd"
- helios/src/frontend/images/record.rs:116 — a version-1 record is version 2 minus two count-prefixed sections, 16 bytes apart from a zero-count version 2 — fixed: 3.3 branches on the version byte; writing version 1 for other profiles is declined: not requested by a maintainer — serves "what would need to be PR'd"
- helios/src/frontend/images/packing.rs:584 — the window upload is padded to 258 entries while the load check accepts 18; `Vec::resize` would truncate silently — declined: not requested by a maintainer and no failing input is known; Glimmer's one shared buffer holds 258 entries
- helios/src/frontend/images/conditioned.rs:243 — the window plan is a pure function of geometry — fixed: 3.3 compares against the computed plan — serves "what would need to be PR'd"
- helios/src/frontend/images/muse_glimmer.rs:99 — the geometry fallback can exceed `max_image_tokens` — declined: `check_image_patches` at line 106 already rejects it under default limits
- helios/src/frontend/images/muse_glimmer.rs:240 — `cpython_set_order` mirrors a CPython detail; the parity test returns early without a Python environment — declined: carried behavior; 5.1 lists the parity test as unrun when it skipped
- helios/src/runtime_core/protobuf.rs:178 — no wire round-trip test for profile 11 — fixed: 3.1 — serves "what would need to be PR'd"
- recipes `tests/recipes/muse_glimmer_nvfp4/test_preparation.py:151` — the keyword guard skips `hyperflare_recipes.` callables — declined: not requested by a maintainer
- recipes `hyperflare_recipes/recipes/muse_glimmer_nvfp4/bootstrap.py:67` — only `context` duplicates the recipe declaration — fixed: 2.2 — serves "what would need to be PR'd"

## Reframe

- Wrong assumption: the triage comment and the automated review on PR #229 were the whole contract the PRs must meet, and every defect the plan's own hunt found was welcome in them.
- Corrected model: the contract is each repository's `AGENTS.md` and `docs/design-review.md` at the tip the branch is cut on. Read at `upstream/main`, `AGENTS.md` requires a `Discord:` line (line 144), the prose skill for every piece of prose (line 46), unrun checks in `docs/TODO.txt` (line 57), and a maintainer request or a demonstrated defect behind each edit (line 165); `docs/design-review.md` line 22 reserves a new captured-graph operation contract for the project owner. The maintainer's 2026-11-24 triage is the request that covers the split; the 2026-11-08 triage left checkpoint selection, recipe and frontend ownership and the context contract to a maintainer.
- Approach delta: three edits with no requester leave the PRs (the window-minimum sizing and resize check, version-1 writes for other profiles, the widened keyword guard). The profile 11 wire round-trip test stays, because it exercises a field the PR itself adds. The task constraints gain the re-read, the staged-diff review, the prose skill and the `Discord: djRadRacer` line. Unrun checks are written to each branch's `docs/TODO.txt` before its commit. The reply states the alias the recipe now takes and ends with one question, whether the two window inputs of the `vision` graph need the project owner's approval: Glimmer reuses the `vision` graph kind (recipes `hyperflare_recipes/recipes/muse_glimmer_nvfp4/contract.py` lines 16 and 17) and adds `vision_cu_window_seqlens` and `vision_reverse_index` (helios/src/frontend/images/packing.rs:69).
- Tasks reframed: 1.1, 2.4, 3.2, 3.3, 4.2, 5.1 and 5.2 each carry a `reframed:` line; none is obsolete.
- Lesson: openspec/lessons.md#read-upstreams-contribution-rules-before-planning-a-pr — read both repositories' contribution rules at the target tips and give every planned edit a requester before writing tasks
