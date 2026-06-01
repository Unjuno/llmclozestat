from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from llmclozestat.backend_probe import load_model_match_policy, match_model_names
from llmclozestat.item_validation import ItemValidationResult
from llmclozestat.runner import (
    RunConfigurationError,
    _ensure_valid_items,
    _ensure_valid_model,
    _load_items,
    _load_toml,
    _required_str,
    _resolve,
    _retry_config,
    _table,
)


def validate_run_config_file(config_path: Path) -> ItemValidationResult:
    result = ItemValidationResult()
    try:
        info = inspect_run_config(config_path)
    except Exception as exc:
        result.add_error("run_config_invalid", str(exc), str(config_path))
        return result

    result.info.append(info)

    if info["output_directory_non_empty"] and not info["overwrite"]:
        result.add_error(
            "output_directory_not_empty",
            "Output submission directory is not empty and run.overwrite is false",
            info["submission_path"],
        )

    if not info["model_name_match_ok"]:
        result.add_error(
            "backend_model_name_mismatch",
            "backend.model_name does not match the model repository metadata. Add model.backend_model_name or model.model_names if this runtime alias belongs to the repository model.",
            "backend.model_name",
        )

    if not info["api_key_env_set"]:
        result.add_warning(
            "api_key_env_not_set",
            f"Environment variable is not set: {info['api_key_env']}",
            "backend.api_key_env",
        )

    return result


def inspect_run_config(config_path: Path) -> dict[str, Any]:
    config = _load_toml(config_path)
    root = config_path.parent

    run_cfg = _table(config, "run")
    backend_cfg = _table(config, "backend")
    prompt_cfg = _table(config, "prompt")
    generation_cfg = _table(config, "generation")
    parser_cfg = _table(config, "parser") if isinstance(config.get("parser"), dict) else {
        "normalization": "v0_minimal",
        "extraction_modes_enabled": ["exact_full_text", "segment"],
    }
    retry_cfg = _retry_config(config.get("retry"))

    model_path = _resolve(root, str(run_cfg.get("model_toml", "model.toml")))
    _ensure_valid_model(model_path)
    model_toml = _load_toml(model_path)
    model_cfg = _table(model_toml, "model")
    model_match_policy = load_model_match_policy(model_path)

    dataset_path = _resolve(root, _required_str(run_cfg, "dataset_path", "run"))
    _ensure_valid_items(dataset_path)
    items = _load_items(dataset_path)
    if not items:
        raise RunConfigurationError(f"dataset has no items: {dataset_path}")

    dataset_id = str(items[0].get("dataset_id", ""))
    if not dataset_id:
        raise RunConfigurationError("first dataset item has no dataset_id")
    if any(item.get("dataset_id") != dataset_id for item in items):
        raise RunConfigurationError("all items in one run must share dataset_id")

    submitter_id = _required_str(run_cfg, "submitter_id", "run")
    run_id = str(run_cfg.get("run_id") or "<auto>")
    trials_per_item = int(run_cfg.get("trials_per_item", 1))
    if trials_per_item < 1:
        raise RunConfigurationError("run.trials_per_item must be >= 1")
    total_trials = len(items) * trials_per_item

    backend_type = str(backend_cfg.get("type", "openai_compatible"))
    if backend_type != "openai_compatible":
        raise RunConfigurationError(f"unsupported backend.type: {backend_type}")
    model_name = _required_str(backend_cfg, "model_name", "backend")
    allowed_model_names = model_match_policy["allowed_model_names"]
    matched_model_names = match_model_names([model_name], allowed_model_names)
    model_name_match_ok = bool(matched_model_names)
    api_key_env = str(backend_cfg.get("api_key_env", "OPENAI_API_KEY"))

    _required_str(prompt_cfg, "prompt_template_id", "prompt")
    _required_str(prompt_cfg, "prompt_language", "prompt")
    _required_str(prompt_cfg, "blank_rendering", "prompt")
    int(prompt_cfg.get("f_shot", 0))

    output_root = _resolve(root, str(run_cfg.get("output_dir", "submissions")))
    submission_path = output_root / submitter_id / run_id
    output_directory_non_empty = submission_path.exists() and any(submission_path.iterdir())
    overwrite = bool(run_cfg.get("overwrite", False))

    return {
        "config_path": str(config_path),
        "dataset_path": str(dataset_path),
        "dataset_id": dataset_id,
        "item_count": len(items),
        "trials_per_item": trials_per_item,
        "total_trials": total_trials,
        "submitter_id": submitter_id,
        "run_id": run_id,
        "submission_path": str(submission_path),
        "output_directory_non_empty": output_directory_non_empty,
        "overwrite": overwrite,
        "model_toml": str(model_path),
        "model_id": _required_str(model_cfg, "model_id", "model"),
        "backend_type": backend_type,
        "provider": str(backend_cfg.get("provider", backend_type)),
        "model_name": model_name,
        "allowed_model_names": allowed_model_names,
        "matched_model_names": matched_model_names,
        "model_name_match_ok": model_name_match_ok,
        "api_key_env": api_key_env,
        "api_key_env_set": bool(os.environ.get(api_key_env)),
        "prompt_template_id": _required_str(prompt_cfg, "prompt_template_id", "prompt"),
        "prompt_language": _required_str(prompt_cfg, "prompt_language", "prompt"),
        "support_mode": str(prompt_cfg.get("support_mode", "zero")),
        "f_shot": int(prompt_cfg.get("f_shot", 0)),
        "blank_rendering": _required_str(prompt_cfg, "blank_rendering", "prompt"),
        "parser_config": parser_cfg,
        "generation_config": generation_cfg,
        "retry_config": retry_cfg,
    }
