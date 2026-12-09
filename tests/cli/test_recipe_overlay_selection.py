# SPDX-FileCopyrightText: Copyright (c) 2026 Flare community contributors
# SPDX-License-Identifier: Apache-2.0

"""Verify `--recipe` selects a checkpoint directory's recipe, including an overlay-declaring one.

Two synthetic recipes declare the same architecture, as the `elephant1` and `qwen38_dense` recipes do for
one checkpoint family, and only one of them declares a `CheckpointOverlay` checkpoint. Naming a recipe
then has to win over the packaging gate that otherwise admits only a plain checkpoint, has to read the
directory's own `config.json` rather than another recipe's overlay carrier, and has to choose whose
command-line options `ignition export --recipe NAME --help` lists.
"""

from dataclasses import dataclass
import json
from types import MappingProxyType

import pytest

from ignition.cli import main
from ignition.declaration import Checkpoint, CheckpointOverlay, RankCosts, Recipe, SamplingDefaults
from ignition.errors import UsageError
from ignition.parameters import ParameterScope, RecipeParameters, param
from ignition.registry import resolve

GIB, MIB = 1 << 30, 1 << 20
ARCHITECTURE = "SynthSharedForCausalLM"
OTHER_ARCHITECTURE = "SynthDenseOnlyForCausalLM"

# The wanted recipe's overlay: sidecars beside the carrier, which stays at the checkpoint root.
OVERLAID = CheckpointOverlay(manifest="elephant-overlay.json", schema="example.elephant.v1", assets_subdir="")
# Another recipe's overlay, whose carrier lives in its own subdirectory beside its own manifest.
OTHER_OVERLAID = CheckpointOverlay(manifest="dense-overlay.json", schema="example.dense.v1",
                                   assets_subdir="dense-assets", required_files=("meta/transform.json",))


@dataclass(frozen=True)
class _DenseParameters(RecipeParameters):
    """Parameters with an option only the plain recipe declares, so the two recipes help differently."""

    dense_option: bool = param(False, flag="--dense-option", scope=ParameterScope.DEPLOYMENT,
                               help="an option only synth_dense declares")


@dataclass(frozen=True)
class _ElephantParameters(RecipeParameters):
    """Parameters with an option only the overlay recipe declares."""

    elephant_option: bool = param(False, flag="--elephant-option", scope=ParameterScope.DEPLOYMENT,
                                  help="an option only synth_elephant declares")


def _checkpoint(name, architecture=ARCHITECTURE, overlay=None):
    return Checkpoint(alias=name, repository=f"example/{name}", revision="ab12cd34" + "0" * 32,
                      architecture=architecture, stored_bytes=12 * GIB, device_bytes=12 * GIB, overlay=overlay)


def _recipe(name, checkpoint, parameters=None):
    return Recipe(name=name, served_model_name=name, checkpoints=(checkpoint,), context=8192, page_tokens=64,
                  parameters=RecipeParameters(max_concurrency=4, max_concurrency_limit=8, prefill_chunk=1024)
                  if parameters is None else parameters,
                  ranks=MappingProxyType({1: RankCosts(MIB, MIB, GIB)}),
                  prepare=lambda *args, **kwargs: None, usage=lambda prepared: (),
                  sampling_defaults=SamplingDefaults(temperature=1., top_p=1., top_k=-1))


def _plain_directory(path):
    """A checkpoint directory that declares `ARCHITECTURE` and carries no overlay manifest."""
    path.mkdir()
    (path / "config.json").write_text(json.dumps({"architectures": [ARCHITECTURE]}))
    return path


def _recipes():
    dense = _recipe("synth_dense", _checkpoint("synth-dense-plain"), _DenseParameters(
        max_concurrency=4, max_concurrency_limit=8, prefill_chunk=1024))
    elephant = _recipe("synth_elephant", _checkpoint("synth-elephant-overlay", overlay=OVERLAID),
                       _ElephantParameters(max_concurrency=4, max_concurrency_limit=8, prefill_chunk=1024))
    return dense, elephant


def test_named_recipe_selects_the_checkpoint_that_declares_the_overlay(tmp_path):
    dense, elephant = _recipes()
    directory = _plain_directory(tmp_path / "elephant-finetune")

    # Without a name the packaging gate admits only the plain checkpoint, so the directory takes the
    # first recipe of its architecture.
    assert resolve(str(directory), recipes=(dense, elephant)).recipe.name == "synth_dense"

    named = resolve(str(directory), recipe_name="synth_elephant", recipes=(dense, elephant))
    assert named.recipe.name == "synth_elephant"
    assert named.checkpoint.overlay is OVERLAID

    # Naming a recipe that declares no checkpoint for the directory's architecture is refused by name.
    unrelated = _recipe("synth_other", _checkpoint("synth-other-plain", architecture=OTHER_ARCHITECTURE))
    with pytest.raises(UsageError, match="declares no checkpoint for architecture"):
        resolve(str(directory), recipe_name="synth_other", recipes=(dense, elephant, unrelated))


def test_named_recipe_reads_the_directory_not_another_recipes_overlay_carrier(tmp_path):
    dense = _recipe("synth_dense", _checkpoint("synth-dense-overlay", overlay=OTHER_OVERLAID),
                    _DenseParameters(max_concurrency=4, max_concurrency_limit=8, prefill_chunk=1024))
    elephant = _recipe("synth_elephant", _checkpoint("synth-elephant-overlay", overlay=OVERLAID),
                       _ElephantParameters(max_concurrency=4, max_concurrency_limit=8, prefill_chunk=1024))
    # The directory presents only synth_dense's overlay manifest, not the carrier that release names,
    # sitting beside a plain checkpoint directory of the architecture both recipes share.
    directory = tmp_path / "shared-release"
    directory.mkdir()
    (directory / "config.json").write_text(json.dumps({"architectures": [ARCHITECTURE]}))
    (directory / OTHER_OVERLAID.manifest).write_text(json.dumps(
        {"schema": OTHER_OVERLAID.schema, "files": [{"path": "parts/part-0.bin", "bytes": 4}]}))

    # Unnamed, the manifest that is present decides the packaging, so the missing carrier is refused.
    with pytest.raises(UsageError, match="lacks safetensors assets"):
        resolve(str(directory), recipes=(dense, elephant))

    # Naming the other recipe restricts overlay detection to that recipe, so the dense manifest cannot
    # decide where this recipe's `config.json` is read from.
    named = resolve(str(directory), recipe_name="synth_elephant", recipes=(dense, elephant))
    assert named.recipe.name == "synth_elephant"
    assert named.checkpoint.overlay is OVERLAID


def test_export_recipe_help_lists_the_flags_of_the_named_recipe(tmp_path, capsys):
    dense, elephant = _recipes()
    directory = _plain_directory(tmp_path / "elephant-finetune")

    def listed(*tokens):
        with pytest.raises(SystemExit) as exit_:
            main(["export", *tokens, "--help"], recipes=(dense, elephant))
        assert exit_.value.code == 0
        output = capsys.readouterr().out
        return {token for token in output.split() if token.startswith("--")}

    named = listed("--recipe", "synth_elephant", str(directory))
    assert "--elephant-option" in named
    assert "--dense-option" not in named
    # Naming the recipe of a directory reaches the same options as naming the recipe's own checkpoint.
    assert listed("synth-elephant-overlay") == named
