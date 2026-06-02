from __future__ import annotations

import json
from pathlib import Path
import unittest

from llmclozestat.item_validation import validate_items_file


ROOT = Path(__file__).resolve().parents[1]
DIAGNOSTIC_DATASET = ROOT / "datasets" / "diagnostic_v0" / "items.jsonl"


class DiagnosticV0DatasetTests(unittest.TestCase):
    def test_diagnostic_v0_passes_item_validation(self) -> None:
        result = validate_items_file(DIAGNOSTIC_DATASET)
        self.assertFalse(result.failed, result.to_dict())

    def test_diagnostic_v0_has_expected_probe_coverage(self) -> None:
        items = _load_items()
        self.assertGreaterEqual(len(items), 10)
        self.assertEqual({item["dataset_id"] for item in items}, {"diagnostic_v0"})
        self.assertEqual(len({item["item_id"] for item in items}), len(items))
        self.assertEqual(len({item["variant_id"] for item in items}), len(items))

        primary_skills = {item["primary_skill"] for item in items}
        expected_skills = {
            "causal_direction",
            "spatial_perspective",
            "mirror_body_correspondence",
            "temporal_order",
            "quantity_comparison",
            "formula_representation",
            "domain_term_completion",
            "cross_sentence_dependency",
            "completed_text_format_following",
            "memorized_continuation_detection",
        }
        self.assertTrue(expected_skills.issubset(primary_skills), primary_skills)

    def test_diagnostic_v0_items_have_interpretable_boundaries(self) -> None:
        for item in _load_items():
            with self.subTest(item_id=item["item_id"]):
                validation_target = item["validation_target"]
                self.assertTrue(validation_target["main_question"])
                self.assertTrue(validation_target["hypothesis"])
                self.assertTrue(validation_target["success_condition"])
                self.assertTrue(validation_target["why_this_item_exists"])

                claim_scope = item["claim_scope"]
                self.assertTrue(claim_scope["supports_claim"])
                self.assertGreaterEqual(len(claim_scope["does_not_support"]), 1)
                self.assertGreaterEqual(len(claim_scope["required_conditions"]), 1)
                self.assertTrue(claim_scope["generalization_limit"])

                self.assertEqual(len(item["segments"]), len(item["blanks"]) + 1)
                self.assertEqual(item["review_status"], "draft")
                for blank in item["blanks"]:
                    self.assertGreaterEqual(len(blank["accepted_fills"]), 1)
                    self.assertGreaterEqual(len(blank["known_wrong_fills"]), 1)
                    self.assertGreaterEqual(len(blank["expected_error_patterns"]), 1)


def _load_items() -> list[dict]:
    with DIAGNOSTIC_DATASET.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


if __name__ == "__main__":
    unittest.main()
