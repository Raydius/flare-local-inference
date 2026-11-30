## ADDED Requirements

### Requirement: A patch spanning both repositories is offered as two linked PRs

A patch whose files belong to both the runtime repository and the recipes repository SHALL be offered as one PR per repository, each cut on that repository's recorded upstream tip and holding only files that repository owns; the runtime PR SHALL be pushed first, each PR body SHALL link the other, and the recipes PR body SHALL name the runtime PR as its prerequisite. The recipes PR SHALL leave the Ignition source and the lock as upstream has them. A GPU claim in either body SHALL come from one image built from the two PR heads together, with the lock pinned to the runtime head only in a local commit that is never pushed to either PR.

#### Scenario: Runtime branch holds no recipe-owned path
- **WHEN** `git diff --name-only <core tip>..pr/muse-glimmer` is listed on the runtime branch
- **THEN** no path starts with `ignition/recipes/`, `hyperflare_recipes/`, `qualify/` or `tests/recipes/`, and upstream's `tests/preparation/test_core_boundary.py` passes on the branch

#### Scenario: Recipes branch leaves the lock alone
- **WHEN** `git diff <recipes tip>..pr/muse-glimmer-nvfp4 -- uv.lock` is run on the recipes branch
- **THEN** the diff is empty, and the `pyproject.toml` diff holds only package-data lines

#### Scenario: Evidence names both heads
- **WHEN** a PR body reports an export or a served request
- **THEN** it names the runtime head, the recipes head, the image built from them and the core id, and the other PR's body reports the same four

### Requirement: Text-graph input packing is selected by image layout alone

A runtime PR branch that adds an image profile SHALL select text-graph input packing and its tensor layouts by `ImageLayoutKind` only; a layout that no existing kind describes SHALL get a kind of its own, named for the layout and not for the model.

#### Scenario: No packing arm reads the preparation kind
- **WHEN** `grep -n "image_preparation" helios/src/frontend/images/packing.rs` is run on the runtime branch outside its test module
- **THEN** it prints nothing
