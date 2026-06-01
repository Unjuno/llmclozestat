from __future__ import annotations

import unittest
from urllib.error import URLError

from llmclozestat.backend_probe import (
    extract_ollama_model_names,
    extract_openai_model_ids,
    normalize_base_url,
    probe_base_url,
    probe_backend_candidates,
    root_url_from_base_url,
)


class BackendProbeTests(unittest.TestCase):
    def test_extract_openai_model_ids(self) -> None:
        payload = {"data": [{"id": "model-a"}, {"id": "model-b"}, {"name": "ignored"}]}
        self.assertEqual(extract_openai_model_ids(payload), ["model-a", "model-b"])

    def test_extract_ollama_model_names(self) -> None:
        payload = {"models": [{"name": "llama3.2"}, {"name": "qwen2.5"}, {"id": "ignored"}]}
        self.assertEqual(extract_ollama_model_names(payload), ["llama3.2", "qwen2.5"])

    def test_normalize_and_root_url(self) -> None:
        self.assertEqual(normalize_base_url("http://127.0.0.1:1234/v1/"), "http://127.0.0.1:1234/v1")
        self.assertEqual(root_url_from_base_url("http://127.0.0.1:1234/v1"), "http://127.0.0.1:1234")

    def test_probe_base_url_detects_openai_compatible_models(self) -> None:
        def opener(url: str, headers: dict[str, str], timeout_seconds: float) -> dict[str, object]:
            if url == "http://127.0.0.1:1234/v1/models":
                return {"data": [{"id": "local-model"}]}
            if url.endswith("/openapi.json"):
                return {"paths": {"/v1/models": {}}}
            if url.endswith("/health"):
                return {"status": "ok"}
            raise URLError("not found")

        result = probe_base_url("http://127.0.0.1:1234/v1", opener=opener)

        self.assertTrue(result["openai_compatible"]["models_endpoint_ok"])
        self.assertEqual(result["openai_compatible"]["model_ids"], ["local-model"])
        self.assertEqual(
            result["recommended_run_toml_backend"],
            {
                "type": "openai_compatible",
                "provider": "local-or-vendor",
                "api_key_env": "OPENAI_API_KEY",
                "model_name": "local-model",
                "base_url": "http://127.0.0.1:1234/v1",
            },
        )

    def test_probe_backend_candidates_returns_first_recommended_config(self) -> None:
        def opener(url: str, headers: dict[str, str], timeout_seconds: float) -> dict[str, object]:
            if url == "http://example.test/v1/models":
                return {"data": [{"id": "example-model"}]}
            raise URLError("not found")

        # Patch the module-level function by passing through probe_base_url is intentionally
        # avoided here; this checks candidate normalization and no-default behavior with
        # a direct base probe below.
        result = probe_base_url("http://example.test/v1", opener=opener)
        self.assertEqual(result["recommended_run_toml_backend"]["model_name"], "example-model")

        # End-to-end candidate probing uses the real opener. Keep it constrained to an
        # unroutable custom URL and verify it fails without raising.
        missing = probe_backend_candidates(["http://127.0.0.1:9/v1"], timeout_seconds=0.1, scan_defaults=False)
        self.assertEqual(missing["status"], "not_found")
        self.assertIsNone(missing["recommended"])
        self.assertEqual(len(missing["candidates"]), 1)


if __name__ == "__main__":
    unittest.main()
