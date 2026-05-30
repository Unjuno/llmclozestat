from __future__ import annotations

from pathlib import Path
import unittest
from unittest.mock import patch

from typer.testing import CliRunner

from llmclozestat.cli import _format_progress_event, app


class CliProgressTests(unittest.TestCase):
    def test_format_progress_event_covers_key_run_states(self) -> None:
        self.assertIn(
            "[run] started",
            _format_progress_event(
                {
                    "event": "run_started",
                    "run_id": "run-a",
                    "model_id": "model-a",
                    "dataset_id": "dataset-a",
                    "total_trials": 3,
                    "retry_max_attempts": 2,
                }
            ),
        )
        self.assertEqual(
            _format_progress_event({"event": "trial_started", "trial_id": 1, "total_trials": 3, "item_id": "item-a"}),
            "[run] trial 1/3 started item=item-a",
        )
        self.assertIn(
            "backend_error",
            _format_progress_event(
                {
                    "event": "trial_backend_error",
                    "trial_id": 2,
                    "total_trials": 3,
                    "attempts": 2,
                    "error_type": "RuntimeError",
                    "latency_ms": 12.34,
                }
            ),
        )
        self.assertIn(
            "[run] completed",
            _format_progress_event(
                {
                    "event": "run_completed",
                    "run_id": "run-a",
                    "total_trials": 3,
                    "backend_error_count": 0,
                    "retried_trial_count": 1,
                }
            ),
        )

    def test_run_command_prints_progress_to_stderr_by_default(self) -> None:
        runner = CliRunner()

        def fake_run_from_config(config: Path, progress_callback=None) -> dict[str, object]:
            self.assertIsNotNone(progress_callback)
            assert progress_callback is not None
            progress_callback(
                {
                    "event": "run_started",
                    "run_id": "run-a",
                    "model_id": "model-a",
                    "dataset_id": "dataset-a",
                    "total_trials": 1,
                    "retry_max_attempts": 1,
                }
            )
            progress_callback({"event": "trial_started", "trial_id": 1, "total_trials": 1, "item_id": "item-a"})
            progress_callback(
                {
                    "event": "trial_passed",
                    "trial_id": 1,
                    "total_trials": 1,
                    "attempts": 1,
                    "latency_ms": 10.0,
                }
            )
            progress_callback(
                {
                    "event": "run_completed",
                    "run_id": "run-a",
                    "total_trials": 1,
                    "backend_error_count": 0,
                    "retried_trial_count": 0,
                }
            )
            return {"status": "passed", "run_id": "run-a"}

        with patch("llmclozestat.cli.run_from_config", side_effect=fake_run_from_config):
            result = runner.invoke(app, ["run", "--config", "run.toml"])

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn('"status": "passed"', result.output)
        self.assertIn("[run] started", result.stderr)
        self.assertIn("[run] trial 1/1 started", result.stderr)
        self.assertIn("[run] completed", result.stderr)

    def test_run_command_can_disable_progress_output(self) -> None:
        runner = CliRunner()

        def fake_run_from_config(config: Path, progress_callback=None) -> dict[str, object]:
            self.assertIsNone(progress_callback)
            return {"status": "passed", "run_id": "run-a"}

        with patch("llmclozestat.cli.run_from_config", side_effect=fake_run_from_config):
            result = runner.invoke(app, ["run", "--config", "run.toml", "--no-progress"])

        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn('"status": "passed"', result.output)
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
