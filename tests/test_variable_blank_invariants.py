from __future__ import annotations

import unittest

from llmclozestat.parser_scoring import parse_and_score_item
from llmclozestat.runner import render_item_text, render_prompt


class VariableBlankInvariantTests(unittest.TestCase):
    def test_render_item_text_handles_variable_blank_counts_generically(self) -> None:
        for blank_count in (1, 2, 3, 5, 8):
            with self.subTest(blank_count=blank_count):
                item = _make_variable_blank_item(blank_count)
                rendered = render_item_text(item, "__")
                self.assertEqual(rendered, _render_with_fills(item, ["__"] * blank_count))
                self.assertEqual(rendered.count("__"), blank_count)

    def test_parser_preserves_blank_result_length_order_and_identity_for_variable_blank_counts(self) -> None:
        for blank_count in (1, 2, 3, 5, 8):
            with self.subTest(blank_count=blank_count):
                item = _make_variable_blank_item(blank_count)
                raw_output = _render_with_fills(item, [f"ok_{index}" for index in range(1, blank_count + 1)])

                result = parse_and_score_item(item, raw_output)

                blank_results = result["blank_results"]
                self.assertEqual(len(blank_results), blank_count)
                self.assertEqual(len(blank_results), len(item["blanks"]))
                self.assertTrue(result["item_strict_pass"])
                self.assertEqual(result["item_partial_score"], 1.0)
                for index, blank in enumerate(item["blanks"]):
                    snapshot = blank_results[index]
                    self.assertEqual(snapshot["blank_id"], blank["blank_id"])
                    self.assertEqual(snapshot["position"], blank["position"])
                    self.assertEqual(snapshot["extracted_fill"], f"ok_{index + 1}")
                    self.assertEqual(snapshot["fill_class"], "accepted")
                    self.assertFalse(snapshot["parse_fail"])

    def test_parser_records_partial_failure_per_blank_without_special_case_logic(self) -> None:
        blank_count = 5
        item = _make_variable_blank_item(blank_count)
        fills = [f"ok_{index}" for index in range(1, blank_count + 1)]
        fills[2] = "bad_3"
        raw_output = _render_with_fills(item, fills)

        result = parse_and_score_item(item, raw_output)

        blank_results = result["blank_results"]
        self.assertEqual(len(blank_results), blank_count)
        self.assertFalse(result["item_strict_pass"])
        self.assertEqual(result["item_partial_score"], 4 / 5)
        self.assertEqual(blank_results[0]["fill_class"], "accepted")
        self.assertEqual(blank_results[1]["fill_class"], "accepted")
        self.assertEqual(blank_results[2]["blank_id"], "blank_3")
        self.assertEqual(blank_results[2]["extracted_fill"], "bad_3")
        self.assertEqual(blank_results[2]["fill_class"], "known_wrong")
        self.assertFalse(blank_results[2]["content_pass"])
        self.assertEqual(blank_results[3]["fill_class"], "accepted")
        self.assertEqual(blank_results[4]["fill_class"], "accepted")

    def test_parser_returns_parse_fail_snapshot_for_each_blank_when_structure_does_not_match(self) -> None:
        for blank_count in (1, 2, 4):
            with self.subTest(blank_count=blank_count):
                item = _make_variable_blank_item(blank_count)
                result = parse_and_score_item(item, "not the expected structure")

                blank_results = result["blank_results"]
                self.assertEqual(len(blank_results), blank_count)
                self.assertFalse(result["item_format_pass"])
                self.assertFalse(result["item_strict_pass"])
                for index, blank in enumerate(item["blanks"]):
                    snapshot = blank_results[index]
                    self.assertEqual(snapshot["blank_id"], blank["blank_id"])
                    self.assertEqual(snapshot["position"], blank["position"])
                    self.assertIsNone(snapshot["extracted_fill"])
                    self.assertEqual(snapshot["fill_class"], "parse_fail")
                    self.assertTrue(snapshot["parse_fail"])

    def test_render_prompt_uses_generic_all_blanks_instruction(self) -> None:
        item = _make_variable_blank_item(3)
        prompt = render_prompt(
            item,
            {
                "prompt_template_id": "fill_full_sentence_v1.ja",
                "blank_rendering": "（　　　）",
            },
        )

        self.assertIn("すべての空欄", prompt)
        self.assertIn("完成した全文だけ", prompt)
        self.assertNotIn("2つの空欄", prompt)
        self.assertEqual(prompt.count("（　　　）"), 3)


def _make_variable_blank_item(blank_count: int) -> dict[str, object]:
    if blank_count < 1:
        raise ValueError("blank_count must be >= 1")
    return {
        "dataset_id": "fixture_dataset",
        "probe_id": f"variable_blank_{blank_count}",
        "variant_id": f"variable_blank_{blank_count}.ja",
        "item_id": f"variable_blank_{blank_count}",
        "version": "0.1.0",
        "language": "ja",
        "translation_relation": "original",
        "equivalence_level": "strict",
        "item_type": "multi_blank_cloze_probe",
        "primary_skill": "variable_blank_processing",
        "secondary_tags": ["variable_blank", "invariant"],
        "validation_target": "variable number of blanks are rendered, extracted, and recorded without item-specific code",
        "claim_scope": {
            "supports_claim": "generic blank-array processing invariants",
            "does_not_support": ["benchmark quality", "domain reasoning"],
            "required_conditions": ["synthetic test item"],
            "generalization_limit": "parser/renderer invariant test only",
        },
        "text_with_blanks": _render_with_fills(_segments_and_blanks(blank_count), [f"（blank_{index}）" for index in range(1, blank_count + 1)]),
        "segments": [f"s{index}" for index in range(blank_count + 1)],
        "blanks": [
            {
                "blank_id": f"blank_{index}",
                "position": index,
                "primary_skill": "variable_blank_processing",
                "context_distance": "synthetic",
                "accepted_fills": [f"ok_{index}"],
                "near_miss_fills": [],
                "known_wrong_fills": [f"bad_{index}"],
                "expected_error_patterns": [
                    {
                        "fill": f"bad_{index}",
                        "interpretation": "synthetic known-wrong fill for invariant testing",
                    }
                ],
                "evidence_span": f"s{index - 1}",
            }
            for index in range(1, blank_count + 1)
        ],
        "expected_full_texts": [
            _render_with_fills(_segments_and_blanks(blank_count), [f"ok_{index}" for index in range(1, blank_count + 1)])
        ],
        "ambiguity_level": "low",
        "source_type": "synthetic_fixture",
        "review_status": "reviewed",
    }


def _segments_and_blanks(blank_count: int) -> dict[str, object]:
    return {
        "segments": [f"s{index}" for index in range(blank_count + 1)],
        "blanks": [{"blank_id": f"blank_{index}", "position": index} for index in range(1, blank_count + 1)],
    }


def _render_with_fills(item: dict[str, object], fills: list[str]) -> str:
    segments = item["segments"]
    assert isinstance(segments, list)
    parts: list[str] = []
    for index, segment in enumerate(segments):
        assert isinstance(segment, str)
        parts.append(segment)
        if index < len(fills):
            parts.append(fills[index])
    return "".join(parts)


if __name__ == "__main__":
    unittest.main()
