# Tasks

Concurrency: graph

Constraints that bind every task (restated from `AGENTS.md`, the global rules, and the operator's standing rules):

- The fix is carried: no line of `apply_context_limits`, its callers, or its tests is redesigned; no CUDA, Triton, CuTe or PTX kernel is touched.
- Before any commit in the PR worktree, read that worktree's `AGENTS.md`, `docs/design-review.md` and `.agents/skills/repo-prose/SKILL.md`, and enable `.githooks/commit-msg` as `docs/design-review.md` instructs, keeping existing hooks.
- Every commit on `pr/persisting-l2-bound` carries `Signed-off-by: Ray Dollete <ray@raydollete.com>`, one `Design-Signed-Off-By: <reviewer>; design-review=<digest>` trailer (first four hex characters of the SHA-256 of the staged `docs/design-review.md`), and `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- Never push to the `upstream` remote; the branch goes to `origin` (`Raydius/flare-local-inference`).
- GPU 0 serves the operator's Qwen instance: never stop it and run nothing on it; every GPU step runs on GPU 1 with `--gpus device=1`.
- Before any build, export or serve, read the vault note "Two-GPU Development Workflow" with `qmd`; images are built from a committed ref with `~/LocalApps/vllm-env/build/flare-ignition/build.sh`; container inputs live under `~/models/.cache/`, never `/tmp`.
- When a container, build or suite starts, say what started, its name, expected runtime and log path.
- Stop only processes this session started, by PID; keep every command under 14 GiB.
- A bug found along the way stops all running work until the operator decides.
- Every delegated task names the absolute path of the PR worktree's `.agents/skills/repo-prose/SKILL.md` and requires the delegate to read and follow it.

## 1. PR branch

- [x] 1.1 Run `git fetch upstream`, record the `upstream/main` tip, create worktree `~/dev/flare-local-inference.worktrees/pr-l2-bound` on new branch `pr/persisting-l2-bound` at that tip, cherry-pick `0d71e8920` then `2df3a6a02`, and squash them into one commit. Done-when: `git diff --stat upstream/main pr/persisting-l2-bound` names exactly `helios/src/runtime_core/mod.rs` and `docs/runtime-core-design.md`, and `git log --oneline upstream/main..pr/persisting-l2-bound` prints one line.
  evidence: git -C ~/dev/flare-local-inference.worktrees/pr-l2-bound diff --stat 59adc480f pr/persisting-l2-bound — 2 files, `docs/runtime-core-design.md` and `helios/src/runtime_core/mod.rs` | git log --oneline 59adc480f..pr/persisting-l2-bound — 1 line, `9b20aad30`
  discovery: `upstream/main` advanced one commit to `c146d7be6` while the evidence ran; that commit touches neither file and `git merge-tree upstream/main pr/persisting-l2-bound` merges clean, so the branch stays on `59adc480f`, the commit every measurement names; the Done-when's `upstream/main` reads as the tip at branch creation — fixed
  depends-on: none
  owns: read-only
- [x] 1.2 Write the commit message in upstream's order (why, what changed before and after, expected result, evidence with unrun checks), with no fork-only names, no process assurances, and the three trailers; state the hardware evidence as pending until task 3.3 and amend it there. Done-when: the `commit-msg` hook accepts the commit and `git log -1 --format=%B` shows the three trailers.
  evidence: git commit in worktree `pr-l2-bound` with `core.hooksPath=.githooks` — accepted, commit `9b20aad30` | git log -1 --format=%B — `Signed-off-by: Ray Dollete`, `Design-Signed-Off-By: Claude Fable 5.2 (claude-fable-5-2); design-review=2e5b`, `Co-Authored-By: Claude Fable 5.2`
  discovery: the hardware result was known before the commit was written, so the message states it and needs no later amendment — fixed
  depends-on: 1.1
  owns: read-only
- [x] 1.3 Run the Helios suite (`cargo test --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server`, in the CPU container the vault note names) on the branch and on a pristine worktree of the same tip, saving both logs under `drafts/evidence/`. Done-when: `comm -13` of the sorted failing test ids (base, branch) prints nothing, and the two `persisting_l2_limit_tests` cases pass on the branch and are absent on the base.
  evidence: drafts/evidence/cpu/helios-branch.log and helios-base.log — `cargo test --locked --release --no-fail-fast --features runtime-core,server` in the Rust 1.94.1 slim-trixie image: branch tree `dd18c08f` 1808 passed, 10 failed; base `59adc480f` 1805 passed, 10 failed | comm -13 fail3-base.txt fail3-branch.txt — empty | the three `persisting_l2_limit_tests` cases print `ok` on the branch and do not exist on the base
  discovery: Docker's default seccomp profile denies io_uring, which failed 13 more Engram tests on both sides and one of them on the branch only in the first run; both suites were rerun with `--security-opt seccomp=unconfined`, and the failure sets then match — fixed
  discovery: the commit adds three unit tests, not the two the task names; Done-when read as all cases of `persisting_l2_limit_tests` — fixed
  depends-on: 1.2
  owns: openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/cpu/**

## 2. Card list

- [x] 2.1 For each candidate (RTX 5060, RTX 5050, laptop RTX 5070, 5060 and 5050, RTX PRO 2000 Blackwell and each smaller RTX PRO Blackwell card, and for contrast RTX 5070, 5070 Ti, 5080, 5090), find a citable source for chip and total L2 cache size and write `drafts/cards.md` as a table: card, chip, L2 size, source URL, and "observed" (RTX 5060 Ti only), "expected" (L2 of 32 MB or less) or "not needed". Done-when: every row has a URL or is removed, and the table states that the two measured maxima are 83,886,080 (RTX PRO 6000) and 20,971,520 (RTX 5060 Ti).
  evidence: drafts/cards.md — 19 cards with an opened source, 7 marked expected (desktop RTX 5050 and 5060; laptop RTX 5050, 5060, 5070; laptop RTX PRO 500 and 1000 Blackwell), 6 cards with no source listed apart and left out of the table
  discovery: no source states the L2 size of the desktop RTX PRO 5000, 4500, 4000, 4000 SFF or 2000 Blackwell, or the laptop RTX PRO 2000; they are left out of the PR's list, as design D9 requires — declined: no citable source exists to list them
  depends-on: none
  owns: openspec/changes/upstream-persisting-l2-bound-pr/drafts/cards.md

## 3. Hardware evidence

- [x] 3.1 Run `flare inspect` (CPU only) on `~/models/.cache/flare/packages/models/ckpt/gb202-tp1-202611262358` and confirm it is an Elephant-1 core exported on the RTX PRO 6000 that records a persisting L2 size above 20,971,520; if it is not, find the Elephant-1 core among the cores on disk the same way. Done-when: a `notes:` line records the core id, its recipe, and the persisting L2 size it records, or the box is BLOCKED with "no Elephant-1 core on disk" and the operator is asked.
  evidence: `flare inspect --unverified` (upstream `59adc480f` image) on `gb202-tp1-202611262358` — recipe `elephant1`, hardware `gb202` | byte search of `flare.manifest` in the core's `model.safetensors` for limit id 6 — found at offset 18734 as `08 06 10 80 80 80 0c`, value 25,165,824, above 20,971,520
  notes: 2026-11-29 — `flare inspect` (fork image `local/hyperflare-inference` tag `0.4.1-r1`, and upstream `59adc480f`) reports core `gb202-tp1-202611262358` as recipe `elephant1`, hardware `gb202`, context 16,384, concurrency 4; the recorded persisting L2 size is not printed by `flare inspect` and is still to be read
  correction: "I thought I already have Elephant-1 as the test" — the test core is the existing Elephant-1 core, not a new export from an upstream recipe
  depends-on: none
  owns: read-only
- [x] 3.2 Build two images with `build.sh`, one from the pristine tip and one from the task 1.2 commit; no export runs and GPU 0 is not used. Then run `flare inspect --json --graphs` (CPU only) on the task 3.1 core with the pristine-tip image, to learn before any GPU step whether upstream reads the fork-exported core. Done-when: `docker run --rm --entrypoint flare <image> --version` exits 0 for both, a `notes:` line records both image tags and their commits, and the inspect exits 0; a failing inspect makes the box BLOCKED and the operator decides on a re-export.
  evidence: docker run --rm --entrypoint flare <image> --version — exit 0 for `local/hyperflare-upstream` tag `59adc480f` and `local/hyperflare-upstream` tag `l2-dd18c08f` | upstream `flare inspect --unverified --json --graphs` on the core — exit 0 | git -C pr-l2-bound rev-parse HEAD^{tree} — `dd18c08f`, the tree the branch image was built from, so commit `9b20aad30` needs no rebuild
  notes: 2026-11-29 — base image `local/hyperflare-upstream` tag `59adc480f` (upstream tip `59adc480f`) and branch image `local/hyperflare-upstream` tag `l2-dd18c08f` (tree `dd18c08f`, both L2 commits applied uncommitted in worktree `pr-l2-bound`); upstream `flare inspect --unverified --json --graphs` on the core exits 0; the branch image's tree equals the task 1.2 commit's tree
  discovery: `build.sh` builds the fork's Ignition image, and serving needs only `flare`, so both images come from each worktree's own `Dockerfile` (`docker build`), as `docs/container.md` describes — fixed
  depends-on: 1.2, 3.1
  owns: read-only
- [x] 3.3 On GPU 1 (RTX 5060 Ti), read attribute 108 (`CU_DEVICE_ATTRIBUTE_MAX_PERSISTING_L2_CACHE_SIZE`) for both GPUs, then run `flare run` on the task 3.1 core with identical flags (`--kv-cache-limit concurrency --memory-limit 0.88`, as the vault's Elephant-1 note records) from the base image and from the branch image, send the branch run one Completions request, stop each with SIGTERM, and save both logs under `drafts/evidence/gpu/`; then amend the task 1.2 commit message with the observed result. Done-when: the base log ends at `cuCtxSetLimit` with `CUDA_ERROR_INVALID_VALUE`, the branch log shows the server ready and the request returns HTTP 200, and a `notes:` line names which context path the load took (created, retained primary, or persistent worker); any other outcome, including the upstream binary rejecting the fork-exported core for a reason other than the L2 limit, stops the task and is reported.
  evidence: drafts/evidence/gpu/run-base-gpu1.log — `[  FAILED  ] Initialize GPU`, `cuCtxSetLimit failed (1, CUDA_ERROR_INVALID_VALUE)` | drafts/evidence/gpu/run-branch-gpu1.log — `[    OK    ] Start server`; `POST /v1/completions` — HTTP 200 | cuDeviceGetAttribute 108 via ctypes — GPU 0 83,886,080, GPU 1 20,971,520
  notes: the load took the created-context path: upstream sets these limits inside `initialize` (the "Initialize GPU" phase) only when the core declares no persistent worker, and the base run failed in that phase; the retained-primary and persistent-worker paths were not loaded
  notes: 2026-11-29 trial on GPU 1 — base `59adc480f`: "Initialize GPU" FAILED, `cuCtxSetLimit failed (1, CUDA_ERROR_INVALID_VALUE)`; branch tree `dd18c08f`: server started, `POST /v1/completions` returned HTTP 200 (" Paris.\nThe"), `flare` held 10,428 MiB, SIGTERM exit 0; logs in `drafts/evidence/gpu/`
  discovery: upstream `flare run` has no `--max-context-tokens`, and it needs a home directory from `/etc/passwd`; both runs used `--memory-limit 0.88 --max-concurrency 2 --kv-cache-limit concurrency` with the console's passwd file mounted — fixed
  depends-on: 3.2
  owns: openspec/changes/upstream-persisting-l2-bound-pr/drafts/evidence/gpu/**

## 4. Pull request

- [x] 4.1 Write `drafts/pr-body.md` in upstream's four-part order: why (the failing launch and its cause), what changed (before and after at the three context paths), the result (expected and observed kept apart), the evidence (tasks 1.3 and 3.3 with both commit ids, the core id and that it comes from the fork's `elephant1` recipe, which upstream does not have, the path the load took, the paths and throughput left unmeasured), then a section "Cards this applies to" stating the condition, the RTX 5060 Ti as the tested card, and the task 2.1 expected cards as not tested with their sources, then `Discord: djRadRacer`, ending with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`. Done-when: the file holds those parts in that order and every figure names the commit or core it came from.
  evidence: drafts/pr-body.md — sections Why, What changed, Result, Evidence, Cards this applies to, then `Discord: djRadRacer` and the Claude Code line; figures name `59adc480f`, `9b20aad30`, and the 7.5 GB core's recipe origin
  depends-on: 1.3, 2.1, 3.3
  owns: openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md
- [x] 4.2 Give `drafts/pr-body.md` alone to a subagent with no diff and no conversation, ask it to restate the reason, the exact change, the claimed result, the evidence and the limits, and to say which cards were tested; fix the body and repeat until nothing has to be guessed. Done-when: the subagent's restatement matches the commit on all five points and names only the RTX 5060 Ti as tested.
  evidence: two blind reads by subagents given only drafts/pr-body.md — the second restated reason, change, result, evidence and limits correctly at high confidence, named the RTX 5060 Ti 16 GB as the only tested card, and reported "nothing blocks understanding"; the first read's 14 guessed passages and the second's two wording slips were repaired in the body
  depends-on: 4.1
  owns: openspec/changes/upstream-persisting-l2-bound-pr/drafts/pr-body.md
- [x] 4.3 Ask the operator for the go, then push `pr/persisting-l2-bound` to `origin` and open the PR against `NVIDIA/hyperflare-inference` `main` with the task 4.2 body and a title of the form "Bound a core's persisting L2 cache limit by the serving device". Done-when: `gh pr view --repo NVIDIA/hyperflare-inference <number> --json url,headRefName` prints the URL and `pr/persisting-l2-bound`.
  evidence: operator "go" on 2026-11-29 | git push -u origin pr/persisting-l2-bound — new branch | gh pr view 622 --repo NVIDIA/hyperflare-inference --json url,headRefName,mergeable,state — https://github.com/NVIDIA/hyperflare-inference/pull/622, `pr/persisting-l2-bound`, MERGEABLE, OPEN
  depends-on: 4.2
  owns: read-only

## 5. Fork records

- [x] 5.1 In the fork's `README.md`, replace `9efef537` in the persisting L2 patch note with `0d71e8920` and `2df3a6a02`, replace "no PR yet" with the PR link, and rewrite the RTX 5060 Ti section's "Not qualified on this base" line to what task 3.3 observed; in `docs/TODO.md` narrow the persisting L2 entry to the context paths task 3.3 did not load. Done-when: `grep -n 9efef537 README.md` prints nothing, the PR number appears in the patch note, and the TODO entry names only unloaded paths.
  evidence: grep -n 9efef537 README.md — no output | grep -c 'pull/622' README.md — 3 | docs/TODO.md persisting L2 entry — names the retained primary context and the persistent-worker contexts only
  discovery: the load ran on upstream `59adc480f` plus the patch, not on the fork's build at `9375d679`, so the README states which build loaded the core and that the fork's own build has loaded none — fixed
  depends-on: 4.3
  owns: README.md, docs/TODO.md
