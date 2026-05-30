from __future__ import annotations

import os
from pathlib import Path
import unittest
from unittest.mock import patch

from llmclozestat.run_config_validation import validate_run_config_file


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE_RUN_CONFIG = ROOT / "examples" / "run_configs" / "template_probes_local.toml"


class ExampleRunConfigTests(unittest.TestCase):
    def test_template_probes_local_config_is_preflight_valid(self) -> None:
        with patch.dict(os.environ, {"OPENAI_API_KEY": "fixture-key"}, clear=False):
            result = validate_run_config_file(EXAMPLE_RUN_CONFIG)

        self.assertFalse(result.failed, result.to_dict())
        self.assertEqual(result.warnings, [])
        info = result.info[0]
        self.assertEqual(info["dataset_id"], "template_probes_v0")
        self.assertGreaterEqual(info["item_count"], 2)
        self.assertEqual(info["trials_per_item"], 1)
        self.assertEqual(info["retry_config"]["max_attempts"], 2)


if __name__ == "__main__":
    unittest.main()
