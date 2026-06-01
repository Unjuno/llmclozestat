from __future__ import annotations

import json
import os
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen

DEFAULT_BASE_URLS = (
    "http://127.0.0.1:1234/v1",
    "http://localhost:1234/v1",
    "http://127.0.0.1:8000/v1",
    "http://localhost:8000/v1",
    "http://127.0.0.1:11434/v1",
    "http://localhost:11434/v1",
)

JsonOpener = Callable[[str, dict[str, str], float], dict[str, Any]]


def probe_backend_candidates(
    base_urls: list[str] | None = None,
    *,
    timeout_seconds: float = 1.0,
    api_key_env: str | None = "OPENAI_API_KEY",
    scan_defaults: bool = True,
) -> dict[str, Any]:
    candidates = _candidate_base_urls(base_urls, scan_defaults=scan_defaults)
    headers = _auth_headers(api_key_env)
    results = [probe_base_url(base_url, timeout_seconds=timeout_seconds, headers=headers) for base_url in candidates]
    recommended = _first_recommended_config(results)
    return {
        "status": "passed" if recommended else "not_found",
        "recommended": recommended,
        "candidates": results,
    }


def probe_base_url(base_url: str, *, timeout_seconds: float = 1.0, headers: dict[str, str] | None = None, opener: JsonOpener | None = None) -> dict[str, Any]:
    normalized = normalize_base_url(base_url)
    root_url = root_url_from_base_url(normalized)
    headers = headers or {}
    opener = opener or _get_json

    models_url = f"{normalized}/models"
    openai_models = _safe_get_json(opener, models_url, headers, timeout_seconds)
    openai_model_ids = extract_openai_model_ids(openai_models.get("json")) if openai_models["ok"] else []

    openapi_urls = [f"{root_url}/openapi.json"]
    if normalized != root_url:
        openapi_urls.append(f"{normalized}/openapi.json")
    openapi = [_safe_get_json(opener, url, headers, timeout_seconds) for url in _unique(openapi_urls)]

    health_urls = [f"{root_url}/health"]
    if normalized != root_url:
        health_urls.append(f"{normalized}/health")
    health = [_safe_get_json(opener, url, headers, timeout_seconds) for url in _unique(health_urls)]

    ollama_tags_url = f"{root_url}/api/tags"
    ollama_tags = _safe_get_json(opener, ollama_tags_url, headers, timeout_seconds)
    ollama_model_names = extract_ollama_model_names(ollama_tags.get("json")) if ollama_tags["ok"] else []

    return {
        "base_url": normalized,
        "root_url": root_url,
        "openai_compatible": {
            "models_url": models_url,
            "models_endpoint_ok": bool(openai_model_ids),
            "model_ids": openai_model_ids,
        },
        "openapi": [
            {
                "url": item["url"],
                "ok": item["ok"],
                "status_code": item.get("status_code"),
                "has_paths": isinstance(item.get("json"), dict) and isinstance(item["json"].get("paths"), dict),
            }
            for item in openapi
        ],
        "health": [
            {
                "url": item["url"],
                "ok": item["ok"],
                "status_code": item.get("status_code"),
            }
            for item in health
        ],
        "ollama": {
            "tags_url": ollama_tags_url,
            "tags_endpoint_ok": bool(ollama_model_names),
            "model_names": ollama_model_names,
        },
        "recommended_run_toml_backend": _recommended_config_from_probe(normalized, openai_model_ids),
    }


def normalize_base_url(base_url: str) -> str:
    value = base_url.strip().rstrip("/")
    if not value:
        raise ValueError("base_url must not be empty")
    return value


def root_url_from_base_url(base_url: str) -> str:
    parsed = urlsplit(normalize_base_url(base_url))
    return urlunsplit((parsed.scheme, parsed.netloc, "", "", "")).rstrip("/")


def extract_openai_model_ids(payload: Any) -> list[str]:
    if not isinstance(payload, dict):
        return []
    data = payload.get("data")
    if not isinstance(data, list):
        return []
    ids: list[str] = []
    for item in data:
        if isinstance(item, dict) and isinstance(item.get("id"), str) and item["id"]:
            ids.append(item["id"])
    return ids


def extract_ollama_model_names(payload: Any) -> list[str]:
    if not isinstance(payload, dict):
        return []
    models = payload.get("models")
    if not isinstance(models, list):
        return []
    names: list[str] = []
    for item in models:
        if isinstance(item, dict) and isinstance(item.get("name"), str) and item["name"]:
            names.append(item["name"])
    return names


def _candidate_base_urls(base_urls: list[str] | None, *, scan_defaults: bool) -> list[str]:
    values: list[str] = []
    if base_urls:
        values.extend(base_urls)
    if scan_defaults:
        values.extend(DEFAULT_BASE_URLS)
    return _unique([normalize_base_url(value) for value in values])


def _auth_headers(api_key_env: str | None) -> dict[str, str]:
    if not api_key_env:
        return {}
    api_key = os.environ.get(api_key_env)
    if not api_key:
        return {}
    return {"Authorization": f"Bearer {api_key}"}


def _first_recommended_config(results: list[dict[str, Any]]) -> dict[str, Any] | None:
    for result in results:
        config = result.get("recommended_run_toml_backend")
        if isinstance(config, dict):
            return config
    return None


def _recommended_config_from_probe(base_url: str, model_ids: list[str]) -> dict[str, Any] | None:
    if not model_ids:
        return None
    return {
        "type": "openai_compatible",
        "provider": "local-or-vendor",
        "api_key_env": "OPENAI_API_KEY",
        "model_name": model_ids[0],
        "base_url": base_url,
    }


def _safe_get_json(opener: JsonOpener, url: str, headers: dict[str, str], timeout_seconds: float) -> dict[str, Any]:
    try:
        payload = opener(url, headers, timeout_seconds)
        return {"url": url, "ok": True, "status_code": 200, "json": payload}
    except HTTPError as exc:
        return {"url": url, "ok": False, "status_code": exc.code, "error_type": "HTTPError", "error": str(exc)}
    except URLError as exc:
        return {"url": url, "ok": False, "status_code": None, "error_type": "URLError", "error": str(exc.reason)}
    except TimeoutError as exc:
        return {"url": url, "ok": False, "status_code": None, "error_type": "TimeoutError", "error": str(exc)}
    except Exception as exc:
        return {"url": url, "ok": False, "status_code": None, "error_type": type(exc).__name__, "error": str(exc)}


def _get_json(url: str, headers: dict[str, str], timeout_seconds: float) -> dict[str, Any]:
    request = Request(url, headers={"Accept": "application/json", **headers})
    with urlopen(request, timeout=timeout_seconds) as response:  # nosec B310: local/user-specified endpoint probe by CLI design
        body = response.read().decode("utf-8")
    value = json.loads(body)
    if not isinstance(value, dict):
        raise ValueError("JSON response must be an object")
    return value


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result
