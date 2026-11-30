# Muse Glimmer Recipe File Authorship

Authoring models extracted from `Co-Authored-By` and `Design-Signed-Off-By` commit trailers via `git log --follow -M50%` on `deploy` in `hyperflare-recipes` (`00b7cc16..0ba1b1be`) and pre-split `eebbf1dd` (`98c05f829..eebbf1dde`) in `flare-local-inference`. All Glimmer commits predate the 2026-11-29 principle 14 widening (`44f59df5` in core, `cd289546` in recipes). Where `--follow -M50%` crossed into upstream `muse_spark` ancestors before `00b7cc16`, those pre-Glimmer ancestors are noted separately.

| File (`hyperflare_recipes/recipes/muse_glimmer_nvfp4/…`) | Recipes clone Glimmer commits (`Co-Authored-By` / `Design-Signed-Off-By`) | Pre-split `eebbf1dd` trailers | Pre-Glimmer `--follow -M50%` ancestors |
| --- | --- | --- | --- |
| `__init__.py` | `00b7cc16`, `3a606234`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | `muse_spark` (`0b0aa978`, `3e7efc86`, `4541fcb7`): Codex GPT-6/6.1, Antigravity (Gemini) |
| `assets/chat_template.patch.json` | `00b7cc16`, `3a606234`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `attention.py` | `0140532c`: Claude Fable 5.2; `0bf051d2`: Claude Opus 5.5 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `bootstrap.py` | `00b7cc16`, `74313f2d`, `3a606234`, `b8fa74ec`, `6d134d8b`: Claude Fable 5.1; `6a8e999c`, `0bf051d2`: Claude Opus 5.5; `d5d20b52`, `0140532c`, `6fb43ba2`, `bfa7ae9b`: Claude Fable 5.2 | `98c05f829`, `76370aa39`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | `muse_spark`: Codex GPT-6 / gpt-6-astra, Antigravity (Gemini) |
| `config.py` | `00b7cc16`, `2903c216`, `3a606234`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `contract.py` | `00b7cc16`, `2903c216`, `3a606234`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `decoder.py` | `00b7cc16`, `74313f2d`, `2903c216`, `3a606234`: Claude Fable 5.1; `0140532c`: Claude Fable 5.2; `0bf051d2`: Claude Opus 5.5 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `dflash.py` | `00b7cc16`, `74313f2d`, `2903c216`, `3a606234`, `b8fa74ec`: Claude Fable 5.1; `0140532c`: Claude Fable 5.2 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | `muse_spark`: Codex GPT-6 / gpt-6-astra, Antigravity (Gemini) |
| `draft_config.py` | `00b7cc16`, `3a606234`, `b8fa74ec`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `frontend.py` | `00b7cc16`, `3a606234`: Claude Fable 5.1; `6a8e999c`: Claude Opus 5.5 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `model.py` | `00b7cc16`, `3a606234`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `recipe.py` | `00b7cc16`, `74313f2d`, `2903c216`, `21cce8d2`, `3a606234`, `b8fa74ec`, `6d134d8b`, `278c4eeb`: Claude Fable 5.1; `6a8e999c`, `0bf051d2`: Claude Opus 5.5; `d5d20b52`, `6fb43ba2`: Claude Fable 5.2 | `98c05f829`, `76370aa39`, `eebbf1dde`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `vision.py` | `00b7cc16`, `2903c216`, `3a606234`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `vision_state.py` | `00b7cc16`, `3a606234`: Claude Fable 5.1 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
| `weights.py` | `00b7cc16`, `2903c216`, `3a606234`, `b8fa74ec`: Claude Fable 5.1; `6a8e999c`: Claude Opus 5.5 | `98c05f829`: Claude Fable 5.1, Claude Opus 5.5, Claude Fable 5.2 | none |
