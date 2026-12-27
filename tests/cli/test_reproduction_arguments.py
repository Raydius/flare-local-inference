# SPDX-FileCopyrightText: Copyright (c) 2026 Flare community contributors
# SPDX-License-Identifier: Apache-2.0

"""Verify `--recipe` selection for a checkpoint directory and the reproduction arguments that record it.

Two synthetic recipes declare the same architecture. A checkpoint directory resolves to the first of them
unless `--recipe` names the other, and the named recipe's parameters must govern parsing, `--help`, and the
rebuild record's reproduction arguments, which carry the shard count a unified export gives its children.
"""

import argparse
from dataclasses import dataclass
import json
from types import MappingProxyType

import pytest

from ignition import planning
from ignition.cli import _parser, _subcommand_parser, parse_args, preparation
from ignition.declaration import Checkpoint, RankCosts, Recipe, SamplingDefaults
from ignition.errors import UsageError
from ignition.parameters import ParameterContext, ParameterScope, RecipeParameters, param
from ignition.preparation import rebuild_manifest
from ignition.registry import resolve

GIB, MIB = 1 << 30, 1 << 20
ARCHITECTURE = "ToyForCausalLM"
# The shared atom shard count a unified export hands its children, recorded so a rebuild assembles the
# same layout.
LCM_SHARDS = 4

# `ignition export` options outside the recipe parameters that reproduction arguments omit. Each selects
# where the export reads or writes, who signs it, which host resources preparation uses, or what the
# terminal shows; none changes the prepared model.
NOT_REPRODUCED = frozenset({
    "--help", "--config", "--verbose", "--no-weights", "--reuse-weights", "--publisher-key", "--repo-id",
    "--official-source", "--tuning-gpus", "--compile-gpus", "--transfer-streams", "--rendezvous",
    # A unified export compares payloads it has already assembled; the comparison is not part of a core.
    "--fail-on-divergence",
    # The parent's staging directory; a rebuilt command exports into the shared model cache instead.
    "--_export-destination",
    # The parent's scratch atom blobs; a rebuilt export stages and discards its own.
    "--_lcm-atom-dir",
    # Internal parent-child IPC flags for unified export subprocesses; never recorded.
    "--_rendezvous-fd",
    "--_session-parent-pid",
    # Ephemeral 0600 credential token file passed by Orbit prepare; secrets and host paths are never recorded.
    "--checkpoint-token-file"})
# Reproduced only for a multi-host plan, which a single-host test plan does not exercise.
MULTI_HOST_ONLY = frozenset({"--ranks"})
# Names the tensor-parallel sizes one unified export builds; the record documents one deployment and
# already carries its rank count as `--gpus` or `--ranks`.
UNIFIED_EXPORT_ONLY = frozenset({"--tp"})


@dataclass(frozen=True)
class ToyBParameters(RecipeParameters):
    """Parameters with an option only the second recipe declares, so the two recipes parse differently."""

    toy_b_option: bool = param(False, flag="--toy-b-option", scope=ParameterScope.DEPLOYMENT,
                               help="an option only toy_b declares")


def _recipe(name, parameters):
    checkpoint = Checkpoint(alias=f"{name}-alias", repository=f"example/{name}", revision="ab12cd34" + "0" * 32,
                            architecture=ARCHITECTURE, stored_bytes=GIB, device_bytes=GIB)
    return Recipe(name=name, served_model_name=name, checkpoints=(checkpoint,), context=8192, page_tokens=64,
                  parameters=parameters, ranks=MappingProxyType({1: RankCosts(MIB, MIB, GIB)}),
                  prepare=lambda *args, **kwargs: None, usage=lambda prepared: (),
                  sampling_defaults=SamplingDefaults(temperature=1., top_p=1., top_k=-1))


TOY_A = _recipe("toy_a", RecipeParameters(max_concurrency=4, max_concurrency_limit=8, prefill_chunk=1024))
TOY_B = _recipe("toy_b", ToyBParameters(max_concurrency=4, max_concurrency_limit=8, prefill_chunk=1024))
RECIPES = (TOY_A, TOY_B)


@pytest.fixture
def directory(tmp_path, monkeypatch):
    """A checkpoint directory both recipes support, with an empty configuration file beside it."""
    folder = tmp_path / "toy-finetune"
    folder.mkdir()
    (folder / "config.json").write_text(json.dumps({"architectures": [ARCHITECTURE]}))
    (tmp_path / "config.toml").write_text("")
    monkeypatch.chdir(tmp_path)
    return folder


def _export(*tokens):
    return parse_args(["export", *tokens, "--config", "config.toml"], recipes=RECIPES)


def test_a_directory_takes_the_first_recipe_for_its_architecture_without_recipe(directory):
    assert resolve(str(directory), recipes=RECIPES).recipe is TOY_A
    assert _export(str(directory)).recipe_name is None
    with pytest.raises(UsageError, match="--toy-b-option is not supported by toy_a-alias"):
        _export(str(directory), "--toy-b-option")


def test_recipe_selects_the_parameters_a_directory_parses_with(directory):
    args = _export(str(directory), "--recipe", "toy_b", "--toy-b-option")
    assert args.recipe_name == "toy_b" and args.toy_b_option is True
    assert _export(str(directory), "--recipe=toy_b").recipe_name == "toy_b"


def test_recipe_selects_the_parameters_directory_help_lists(directory, capsys):
    with pytest.raises(SystemExit) as named:
        _export(str(directory), "--recipe", "toy_b", "--help")
    assert named.value.code == 0
    assert "--toy-b-option" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        _export(str(directory), "--help")
    assert "--toy-b-option" not in capsys.readouterr().out


def test_recipe_is_refused_for_an_alias_and_for_an_unknown_name(directory):
    with pytest.raises(UsageError, match="--recipe applies to a checkpoint directory MODEL"):
        _export("toy_a-alias", "--recipe", "toy_b")
    with pytest.raises(UsageError, match="unknown recipe 'toy_c'"):
        _export(str(directory), "--recipe", "toy_c")


def _directory_plan(directory):
    model = resolve(str(directory), recipe_name="toy_b", recipes=RECIPES)
    gpu = planning.Gpu(0, "NVIDIA RTX PRO 6000 Blackwell", "GPU-0000", 96 * GIB, 95 * GIB, (12, 0))
    return model, planning.plan(model.recipe, model.checkpoint, (gpu,), selected=(0,), reserve_bytes=0,
                                lcm_shards=LCM_SHARDS)


def test_directory_reproduction_names_the_recipe_and_parses_back(directory):
    model, plan = _directory_plan(directory)
    arguments = rebuild_manifest.reproduction_arguments(model, plan, compiled_forwards=True)
    assert arguments[:3] == ["ignition", "export", "toy-finetune"]
    assert arguments[arguments.index("--recipe") + 1] == "toy_b"
    assert not any(str(directory.parent) in argument for argument in arguments)
    assert parse_args([*arguments[1:], "--config", "config.toml"], recipes=RECIPES).recipe_name == "toy_b"


def test_rebuild_record_carries_the_lcm_shard_count_and_replans_identically(directory):
    model, plan = _directory_plan(directory)
    arguments = rebuild_manifest.reproduction_arguments(model, plan, compiled_forwards=True)
    assert arguments[arguments.index("--_lcm-shards") + 1] == str(LCM_SHARDS)
    rebuilt = parse_args([*arguments[1:], "--config", "config.toml"], recipes=RECIPES)
    assert rebuilt.lcm_shards == LCM_SHARDS
    second = planning.plan(model.recipe, model.checkpoint, plan.gpus, selected=(0,), reserve_bytes=0,
                           parameters=preparation.resolve_parameters(model, rebuilt),
                           lcm_shards=rebuilt.lcm_shards)
    assert second.parameters == plan.parameters
    assert second.parameter_context.lcm_shards == plan.parameter_context.lcm_shards


def test_every_export_flag_outside_the_recipe_parameters_is_reproduced_or_listed(directory):
    model, plan = _directory_plan(directory)
    exporting = _subcommand_parser(_parser(recipes=RECIPES, recipe=model.recipe, checkpoint=model.checkpoint), "export")
    context = ParameterContext(recipe=model.recipe, checkpoint=model.checkpoint, root=model.recipe.parameters,
                               defaults=model.recipe.parameters, command="export")
    parameter_flags = set(model.recipe.parameters.option_arities(context))
    base = {action.option_strings[-1] for action in exporting._actions
            if action.option_strings and not parameter_flags & set(action.option_strings)
            and not isinstance(action, argparse._HelpAction)}
    recorded = {argument for argument in rebuild_manifest.reproduction_arguments(model, plan, compiled_forwards=True)
                if argument.startswith("--")}
    assert sorted(base - recorded - NOT_REPRODUCED - MULTI_HOST_ONLY - UNIFIED_EXPORT_ONLY) == []
    assert not NOT_REPRODUCED & recorded
