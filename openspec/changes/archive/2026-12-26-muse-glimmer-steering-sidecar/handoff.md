# Handoff — `muse-glimmer-steering-sidecar`

**Objective.** Backport upstream `hyperflare-recipes` PR #689 (`2c2ef761df2530d0c4410e8523d28cf5924d3c30`) for Muse Glimmer 1.5 `--steering-sidecar`, record the temporary patch in both READMEs, build `local/flare-ignition:0.7.10-r2`, stage and CPU-validate the Cobalt sidecar, and verify the ready-to-run DUO export plan (no GPU export).

**Requirements.** The owner's words that govern this change are `proposal.md` `## Stated Requirements` — read them before any other action.

## Location and Stage

- **Core worktree:** `/home/rjdollete/dev/flare-local-inference.worktrees/glimmer-steering-rebase-or-patch-h9oukd` (`wt/glimmer-steering-rebase-or-patch-h9oukd` @ `e37879247`; only untracked `openspec/changes/muse-glimmer-steering-sidecar/`).
- **Recipes worktree:** `/home/rjdollete/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr` (`wt/glimmer-1-5-steering-sidecar-pr-238tlr` @ `bfa22a12a`, clean; `2c2ef761d` already fetched locally).
- **Stage:** Tier 2 `Type: feature` planning complete (`radflow-lint` clean, `openspec validate --strict` valid, `skip_specs: true`, blind `rad-design-reviewer` reconciled in `design.md`, 0/5 tasks done).

## Standing Constraints and Environment Notes

- **Hard limits:** Do not touch running containers or GPU 0 (serves live `2026-12-23-muse-glimmer-1.5-nvfp4-v0.7.10-r1-1798047575204`), run the export, edit/delete live BF16 profile/package/`0.7.10-r1`, publish externally, or cut a release tag. Keep `~/dev/hyperflare-recipes` `deploy` untouched until post-verify landing.
- **Container pytest:** `0.7.10-r1`/`0.7.10-r2` omit `pytest`; run GPU-less `--network none -m 14g` containers mounting `$HOME` paths directly (never `/tmp`), appending `/home/rjdollete/dev/flare-local-inference/.venv/lib/python3.12/site-packages:/host-sp:ro` to `PYTHONPATH`.
- **Image build:** Pass `FLARE_RECIPES_SRC=/home/rjdollete/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr` and explicit core SHA `aacb8a89b27ddac72511801be83ded9f54cbf0f2` to `~/LocalApps/vllm-env/build/flare-ignition/build.sh` (core `deploy` is ahead of `uv.lock`). Leave `pyproject.toml`, `uv.lock`, and pins unchanged.
- **Commits:** Satisfy `.githooks/commit-msg` (four ordered headings + freshly audited personal `Audit-Attestation:` and `Design-Signed-Off-By:` trailers per `docs/design-review.md`) and `.agents/skills/repo-prose/SKILL.md`.

## Resume Prompt

```text
/rad-apply muse-glimmer-steering-sidecar

Read openspec/changes/muse-glimmer-steering-sidecar/handoff.md first, recheck git state in both worktrees (/home/rjdollete/dev/flare-local-inference.worktrees/glimmer-steering-rebase-or-patch-h9oukd and /home/rjdollete/dev/hyperflare-recipes.worktrees/glimmer-1-5-steering-sidecar-pr-238tlr), and execute tasks 1.1 through 3.1 within all hard limits (no running container or GPU 0 contact, no live profile/0.7.10-r1 edits, no external publish or release tag).
```
