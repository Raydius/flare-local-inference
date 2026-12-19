# SPDX-FileCopyrightText: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-FileCopyrightText: Copyright (c) 2026 Flare community contributors
# SPDX-License-Identifier: Apache-2.0

"""ModelOpt NVFP4 and W4A16_NVFP4 quantization config expansion tests."""

import copy

import pytest

from ignition.preparation.quantization import (
    linear_format,
    modelopt_nvfp4_layers,
    modelopt_w4a16_nvfp4_layers,
    quantized_layers,
)


W4A16_DRAFT_CONFIG = {
    "quantization_config": {
        "quant_method": "modelopt",
        "quant_algo": "W4A16_NVFP4",
        "group_size": 16,
        "kv_cache_quant_algo": None,
        "exclude_modules": [
            "candidate_selector*",
            "*attention_conv*",
            "*mlp_conv*",
            "*embed_tokens*",
            "*lm_head*",
        ],
    },
}

NVFP4_CONFIG = {
    "quantization_config": {
        "quant_method": "modelopt",
        "quant_algo": "NVFP4",
        "config_groups": {
            "group_0": {
                "weights": {"num_bits": 4, "group_size": 16, "type": "float"},
                "input_activations": {"num_bits": 4, "group_size": 16, "type": "float"},
            }
        },
        "ignore": ["lm_head", "model.vision*"],
    },
}


def test_modelopt_w4a16_nvfp4_layers_expands_and_filters_exclude_modules():
    candidates = [
        "fc",
        "layers.0.self_attn.q_proj",
        "layers.0.self_attn.k_proj",
        "layers.0.mlp.gate_proj",
        "layers.0.attention_conv.kernel_projection",
        "layers.0.mlp_conv.kernel_projection",
        "candidate_selector.hidden_projection",
        "embed_tokens",
        "lm_head",
    ]
    layers = modelopt_w4a16_nvfp4_layers(copy.deepcopy(W4A16_DRAFT_CONFIG), candidates)
    assert layers == {
        "fc": {"quant_algo": "W4A16_NVFP4", "group_size": 16},
        "layers.0.self_attn.q_proj": {"quant_algo": "W4A16_NVFP4", "group_size": 16},
        "layers.0.self_attn.k_proj": {"quant_algo": "W4A16_NVFP4", "group_size": 16},
        "layers.0.mlp.gate_proj": {"quant_algo": "W4A16_NVFP4", "group_size": 16},
    }
    assert linear_format(layers, "fc") == "nvfp4"


def test_modelopt_w4a16_nvfp4_layers_defaults_to_no_exclusions_when_omitted():
    cfg = {
        "quantization_config": {
            "quant_method": "modelopt",
            "quant_algo": "W4A16_NVFP4",
            "group_size": 16,
            "kv_cache_quant_algo": None,
        }
    }
    assert modelopt_w4a16_nvfp4_layers(cfg, ("fc", "layers.0.mlp.down_proj")) == {
        "fc": {"quant_algo": "W4A16_NVFP4", "group_size": 16},
        "layers.0.mlp.down_proj": {"quant_algo": "W4A16_NVFP4", "group_size": 16},
    }


@pytest.mark.parametrize(
    "override",
    [
        {"quant_method": "modelopt_mixed"},
        {"quant_algo": "NVFP4"},
        {"group_size": 32},
        {"group_size": None},
        {"kv_cache_quant_algo": "FP8"},
        {"exclude_modules": "lm_head"},
        {"exclude_modules": [123]},
        {"exclude_modules": None},
    ],
)
def test_modelopt_w4a16_nvfp4_layers_rejects_invalid_configs(override):
    cfg = copy.deepcopy(W4A16_DRAFT_CONFIG)
    cfg["quantization_config"].update(override)
    with pytest.raises(ValueError, match="W4A16_NVFP4"):
        modelopt_w4a16_nvfp4_layers(cfg, ("fc",))


def test_modelopt_nvfp4_layers_and_mixed_precision_unchanged():
    layers = modelopt_nvfp4_layers(
        copy.deepcopy(NVFP4_CONFIG),
        ("lm_head", "model.vision_tower.fc1", "model.layers.0.mlp.gate_proj"),
    )
    assert layers == {"model.layers.0.mlp.gate_proj": {"quant_algo": "NVFP4", "group_size": 16}}
    mixed = {
        "quantization_config": {
            "quant_method": "modelopt",
            "quant_algo": "MIXED_PRECISION",
            "kv_cache_quant_algo": None,
            "quantized_layers": {
                "model.language_model.layers.0.mlp.gate_proj": {"quant_algo": "NVFP4", "group_size": 16},
                "model.language_model.layers.0.self_attn.q_proj": {"quant_algo": "W4A16_NVFP4", "group_size": 16},
                "model.vision_tower.layers.0.attn.q_proj": {"quant_algo": "MXFP8", "group_size": 32},
            },
        }
    }
    parsed = quantized_layers(mixed)
    assert linear_format(parsed, "model.language_model.layers.0.mlp.gate_proj") == "nvfp4"
    assert linear_format(parsed, "model.language_model.layers.0.self_attn.q_proj") == "nvfp4"
    assert linear_format(parsed, "model.vision_tower.layers.0.attn.q_proj") == "mxfp8"
