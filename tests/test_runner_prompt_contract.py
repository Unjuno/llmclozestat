from __future__ import annotations

import unittest

from llmclozestat.runner import render_prompt


class RunnerPromptContractTests(unittest.TestCase):
    def test_japanese_v2_prompt_requires_all_blanks_and_completed_full_text_only(self) -> None:
        item = {
            "segments": ["空は", "で、海は", "です。"],
            "blanks": [{"blank_id": "b1"}, {"blank_id": "b2"}],
        }
        prompt = render_prompt(
            item,
            {
                "prompt_template_id": "fill_full_sentence_v2.ja",
                "blank_rendering": "（　　　）",
            },
        )

        self.assertIn("本文中のすべての空欄を埋めてください。", prompt)
        self.assertIn("完成済み本文のみ", prompt)
        self.assertIn("説明", prompt)
        self.assertIn("候補列挙", prompt)
        self.assertIn("Markdown", prompt)
        self.assertIn("JSON", prompt)
        self.assertIn("ラベル", prompt)
        self.assertIn("空欄記号を残さない", prompt)
        self.assertIn("空欄以外の本文は正確に保持", prompt)
        self.assertIn("1つの完成済み本文だけ", prompt)
        self.assertIn("空は（　　　）で、海は（　　　）です。", prompt)

    def test_english_v2_prompt_requires_all_blanks_and_completed_full_text_only(self) -> None:
        item = {
            "segments": ["The sky is ", " and the sea is ", "."],
            "blanks": [{"blank_id": "b1"}, {"blank_id": "b2"}],
        }
        prompt = render_prompt(
            item,
            {
                "prompt_template_id": "fill_full_sentence_v2.en",
                "blank_rendering": "___",
            },
        )

        self.assertIn("Fill all blanks in the text.", prompt)
        self.assertIn("Return only the completed full text.", prompt)
        self.assertIn("Do not explain.", prompt)
        self.assertIn("Do not list alternatives.", prompt)
        self.assertIn("Do not use Markdown.", prompt)
        self.assertIn("Do not use JSON wrappers.", prompt)
        self.assertIn("Do not use labels", prompt)
        self.assertIn("Do not leave any blank marker unfilled.", prompt)
        self.assertIn("Preserve all non-blank source text exactly.", prompt)
        self.assertIn("One model call produces one completed text output.", prompt)
        self.assertIn("The sky is ___ and the sea is ___.", prompt)


if __name__ == "__main__":
    unittest.main()
