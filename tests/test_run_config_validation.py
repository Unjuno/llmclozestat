from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from llmclozestat.run_config_validation import inspect_run_config, validate_run_config_file


EXPECTED_FULL_TEXT = "あなたが鏡の前で現実の右手を上げる。鏡の中の像で上がっている手は、現実のあなたの右手に対応する。"


class RunConfigValidationTests(unittest.TestCase):
    def test_validate_run_config_passes_without_calling_backend(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_project_files(root)

            with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-key"}, clear=False):
                result = validate_run_config_file(root / "run.toml")

            self.assertFalse(result.failed, result.to_dict())
            self.assertEqual(result.warnings, [])
            info = result.info[0]
            self.assertEqual(info["dataset_id"], "smoke_v0")
            self.assertEqual(info["item_count"], 1)
            self.assertEqual(info["total_trials"], 1)
            self.assertEqual(info["model_id"], "model-a")
            self.assertEqual(info["model_name"], "fixture-model")
            self.assertEqual(info["allowed_model_names"], ["model-a", "fixture-model"])
            self.assertEqual(info["matched_model_names"], ["fixture-model"])
            self.assertTrue(info["model_name_match_ok"])
            self.assertTrue(info["api_key_env_set"])

    def test_validate_run_config_fails_when_backend_model_name_is_not_allowed(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_project_files(root, backend_model_name="wrong-model")

            with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-key"}, clear=False):
                result = validate_run_config_file(root / "run.toml")

            self.assertTrue(result.failed)
            self.assertEqual(result.errors[0].code, "backend_model_name_mismatch")
            self.assertFalse(result.info[0]["model_name_match_ok"])
            self.assertEqual(result.info[0]["matched_model_names"], [])

    def test_validate_run_config_warns_when_api_key_env_is_missing(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_project_files(root, api_key_env="MISSING_FIXTURE_KEY")

            with patch.dict(os.environ, {}, clear=True):
                result = validate_run_config_file(root / "run.toml")

            self.assertFalse(result.failed, result.to_dict())
            self.assertEqual(len(result.warnings), 1)
            self.assertEqual(result.warnings[0].code, "api_key_env_not_set")
            self.assertFalse(result.info[0]["api_key_env_set"])

    def test_validate_run_config_fails_on_non_empty_output_directory(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_project_files(root)
            run_dir = root / "submissions" / "user-a" / "smoke_v0-20260528T120000Z-a1b2c3"
            run_dir.mkdir(parents=True)
            (run_dir / "existing.txt").write_text("existing\n", encoding="utf-8")

            with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-key"}, clear=False):
                result = validate_run_config_file(root / "run.toml")

            self.assertTrue(result.failed)
            self.assertEqual(result.errors[0].code, "output_directory_not_empty")

    def test_inspect_run_config_uses_auto_run_id_placeholder_without_creating_files(self) -> None:
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            _write_project_files(root, include_run_id=False)

            with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-key"}, clear=False):
                info = inspect_run_config(root / "run.toml")

            self.assertEqual(info["run_id"], "<auto>")
            self.assertFalse(Path(info["submission_path"]).exists())


def _write_project_files(root: Path, *, api_key_env: str = "OPENAI_API_KEY", include_run_id: bool = True, backend_model_name: str = "fixture-model") -> None:
    dataset_dir = root / "datasets" / "smoke_v0"
    dataset_dir.mkdir(parents=True)
    (dataset_dir / "items.jsonl").write_text(json.dumps(_valid_item(), ensure_ascii=False) + "\n", encoding="utf-8")

    (root / "model.toml").write_text(
        """
[model]
model_id = "model-a"
family = "fixture"
source = "local"
source_repo = "unknown"
revision = "test"
quantization = "none"
backend = "fixture"
backend_version = "test"
backend_model_name = "fixture-model"

[policy]
one_model_repo = true
allow_mixed_model_ids = false
""".strip()
        + "\n",
        encoding="utf-8",
    )

    run_id_line = 'run_id = "smoke_v0-20260528T120000Z-a1b2c3"\n' if include_run_id else ""
    (root / "run.toml").write_text(
        f"""
[run]
submitter_id = "user-a"
{run_id_line}dataset_path = "datasets/smoke_v0/items.jsonl"
trials_per_item = 1
output_dir = "submissions"
overwrite = false
model_toml = "model.toml"

[backend]
type = "openai_compatible"
provider = "fixture"
api_key_env = "{api_key_env}"
model_name = "{backend_model_name}"

[prompt]
prompt_template_id = "fill_full_sentence_v1.ja"
prompt_language = "ja"
support_mode = "zero"
f_shot = 0
blank_rendering = "（　　　）"

[generation]
temperature = 0
top_p = 1.0
seed = 1
max_tokens = 64
stop = []

[parser]
normalization = "v0_minimal"
extraction_modes_enabled = ["exact_full_text", "segment"]
fallback_extraction_enabled = false
""".strip()
        + "\n",
        encoding="utf-8",
    )


def _valid_item() -> dict[str, object]:
    return {
        "dataset_id": "smoke_v0",
        "probe_id": "probe-a",
        "variant_id": "variant-a.ja",
        "item_id": "item-a",
        "version": "1.0.0",
        "language": "ja",
        "translation_relation": "original",
        "equivalence_level": "same_claim",
        "item_type": "single_blank_cloze",
        "primary_skill": "mirror_body_correspondence",
        "secondary_tags": ["spatial_reasoning"],
        "validation_target": "body-part correspondence in mirror perspective",
        "claim_scope": "A mirror image of a raised real right hand corresponds to the person's real right hand.",
        "text_with_blanks": "あなたが鏡の前で現実の右手を上げる。鏡の中の像で上がっている手は、現実のあなたの（　　　）手に対応する。",
        "segments": [
            "あなたが鏡の前で現実の右手を上げる。鏡の中の像で上がっている手は、現実のあなたの",
            "手に対応する。",
        ],
        "blanks": [
            {
                "blank_id": "blank_1",
                "position": 1,
                "primary_skill": "mirror_body_correspondence",
                "context_distance": "local",
                "accepted_fills": ["右"],
                "near_miss_fills": [],
                "known_wrong_fills": ["左"],
                "expected_error_patterns": ["mirror_left_right_surface_rule"],
            }
        ],
        "expected_full_texts": [EXPECTED_FULL_TEXT],
        "ambiguity_level": "low",
        "source_type": "synthetic",
        "review_status": "reviewed",
    }


if __name__ == "__main__":
    unittest.main()
