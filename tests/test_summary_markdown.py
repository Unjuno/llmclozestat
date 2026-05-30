from __future__ import annotations

import unittest

from llmclozestat.summary_markdown import render_summary_markdown


class SummaryMarkdownTests(unittest.TestCase):
    def test_render_summary_markdown_includes_run_and_fill_distribution(self) -> None:
        summary = {
            "submitter_id": "user-a",
            "run_id": "run-a",
            "dataset_id": "dataset-a",
            "model_id": "model-a",
            "n_trials": 2,
            "content_pass_rate": 0.5,
            "instruction_following_pass_rate": 1.0,
            "item_format_pass_rate": 1.0,
            "strict_pass_rate": 0.5,
            "parse_fail_rate": 0.0,
            "avg_latency_ms": 12.5,
            "groups": [
                {
                    "probe_id": "probe-a",
                    "variant_id": "variant-a.ja",
                    "item_id": "item-a",
                    "blank_id": "blank_1",
                    "position": 1,
                    "n_trials": 2,
                    "unique_fill_count": 2,
                    "top_fill": "alpha",
                    "top_wrong_fill": "beta",
                    "mean_entropy": 1.0,
                    "fill_distribution": [
                        {"fill_key": "alpha", "fill_class": "accepted", "count": 1, "rate": 0.5},
                        {"fill_key": "beta", "fill_class": "known_wrong", "count": 1, "rate": 0.5},
                    ],
                }
            ],
        }

        markdown = render_summary_markdown(summary)

        self.assertIn("# llmclozestat summary", markdown)
        self.assertIn("## Run", markdown)
        self.assertIn("`dataset_id`", markdown)
        self.assertIn("dataset-a", markdown)
        self.assertIn("## Blank fill distributions", markdown)
        self.assertIn("item-a / blank_1", markdown)
        self.assertIn("alpha", markdown)
        self.assertIn("known_wrong", markdown)


if __name__ == "__main__":
    unittest.main()
