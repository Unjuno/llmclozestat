from __future__ import annotations

import os
from pathlib import Path
import unittest
from unittest.mock import patch

from llmclozestat.run_config_validation import validate_run_config_file


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_PROBES_CONFIG = ROOT / "examples" / "run_configs" / "template_probes_local.toml"
DIAGNOSTIC_V0_CONFIG = ROOT / "examples" / "run_configs" / "diagnostic_v0_local.toml"


class ExampleRunConfigTests(unittest.TestCase):
    def test_template_probes_local_config_is_preflight_valid(self) -> None:
        result = self.validate_example_config(TEMPLATE_PROBES_CONFIG)

        self.assertFalse(result.failed, result.to_dict())
        self.assertEqual(result.warnings, [])
        info = result.info[0]
        self.assertEqual(info["dataset_id"], "template_probes_v0")
        self.assertGreaterEqual(info["item_count"], 2)
        self.assertEqual(info["trials_per_item"], 1)
        self.assertEqual(info["retry_config"]["max_attempts"], 2)

    def test_diagnostic_v0_local_config_is_preflight_valid(self) -> None:
        result = self.validate_example_config(DIAGNOSTIC_V0_CONFIG)

        self.assertFalse(result.failed, result.to_dict())
        self.assertEqual(result.warnings, [])
        info = result.info[0]
        self.assertEqual(info["dataset_id"], "diagnostic_v0")
        self.assertGreaterEqual(info["item_count"], 10)
        self.assertEqual(info["trials_per_item"], 1)
        self.assertEqual(info["prompt_template_id"], "fill_full_sentence_v2.ja")
        self.assertEqual(info["retry_config"]["max_attempts"], 2)

    def validate_example_config(self, config_path: Path):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-key"}, clear=False):
            return validate_run_config_file(config_path)


if __name__ == "__main__":
    unittest.main()
