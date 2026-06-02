from __future__ import annotations

import json
from pathlib import Path
import unittest

from llmclozestat.parser_scoring import parse_and_score_item


ROOT = Path(__file__).resolve().parents[1]
EVAL_FIXTURES = ROOT / "tests" / "fixtures" / "parser_extraction_eval" / "cases.json"


class ParserExtractionEvalTests(unittest.TestCase):
    def test_parser_extraction_eval_cases_exist(self) -> None:
        cases = self.load_cases()
        self.assertGreaterEqual(len(cases), 6)
        kinds = {case["kind"] for case in cases}
        self.assertIn("true_positive", kinds)
        self.assertIn("true_negative", kinds)
        self.assertIn("content_wrong", kinds)

    def test_parser_extraction_eval_cases_match_expected_outputs(self) -> None:
        for case in self.load_cases():
            with self.subTest(case=case["name"]):
                actual = parse_and_score_item(case["item"], case["raw_output"], case.get("parser_config", {}))
                self.assert_expected_subset(case["expected"], actual)

    def test_parser_extraction_eval_summary_counts(self) -> None:
        counts = {"true_positive": 0, "true_negative": 0, "content_wrong": 0}
        for case in self.load_cases():
            actual = parse_and_score_item(case["item"], case["raw_output"], case.get("parser_config", {}))
            kind = case["kind"]
            if kind == "true_positive":
                self.assertTrue(actual["item_strict_pass"], case["name"])
                self.assertTrue(all(not blank["parse_fail"] for blank in actual["blank_results"]), case["name"])
            elif kind == "true_negative":
                self.assertFalse(actual["item_strict_pass"], case["name"])
                self.assertTrue(any(blank["parse_fail"] for blank in actual["blank_results"]), case["name"])
            elif kind == "content_wrong":
                self.assertFalse(actual["item_strict_pass"], case["name"])
                self.assertTrue(all(not blank["parse_fail"] for blank in actual["blank_results"]), case["name"])
                self.assertTrue(any(not blank["content_pass"] for blank in actual["blank_results"]), case["name"])
            else:  # pragma: no cover - protected by fixture review
                self.fail(f"unknown parser extraction eval kind: {kind}")
            counts[kind] += 1

        self.assertGreaterEqual(counts["true_positive"], 2)
        self.assertGreaterEqual(counts["true_negative"], 3)
        self.assertGreaterEqual(counts["content_wrong"], 1)

    def assert_expected_subset(self, expected: dict, actual: dict) -> None:
        for key, expected_value in expected.items():
            self.assertIn(key, actual)
            if key == "blank_results":
                self.assert_blank_results(expected_value, actual[key])
            else:
                self.assertEqual(actual[key], expected_value, {"key": key, "actual": actual})

    def assert_blank_results(self, expected: list[dict], actual: list[dict]) -> None:
        self.assertEqual(len(actual), len(expected), {"expected": expected, "actual": actual})
        for expected_blank, actual_blank in zip(expected, actual, strict=True):
            for key, expected_value in expected_blank.items():
                self.assertIn(key, actual_blank)
                self.assertEqual(
                    actual_blank[key],
                    expected_value,
                    {"key": key, "expected_blank": expected_blank, "actual_blank": actual_blank},
                )

    def load_cases(self) -> list[dict]:
        with EVAL_FIXTURES.open("r", encoding="utf-8") as handle:
            value = json.load(handle)
        self.assertIsInstance(value, list)
        return value


if __name__ == "__main__":
    unittest.main()
