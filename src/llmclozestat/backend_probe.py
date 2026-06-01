from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen

try:  # Python 3.11+
    import tomllib  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore[no-redef]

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
    expected_model_names: list[str] | None = None,
    model_toml_path: Path | None = None,
) -> dict[str, Any]:
    candidates = _candidate_base_urls(base_urls, scan_defaults=scan_defaults)
    headers = _auth_headers(api_key_env)
    expected = _model_match_policy(expected_model_names, model_toml_path)
    results = [probe_base_url(base_url, timeout_seconds=timeout_seconds, headers=headers, expected_model_names=expected["allowed_model_names"]) for base_url in candidates]
    recommended = _first_recommended_config(results)
    status = "passed" if recommended else "not_found"
    if expected["strict"] and not recommended:
        found_any_model = any(result["openai_compatible"]["model_ids"] for result in results)
        if found_any_model:
            status = "blocked"
    return {
        "status": status,
        "model_match_policy": expected,
        "recommended": recommended,
        "candidates": results,
    }


def probe_base_url(
    base_url: str,
    *,
    timeout_seconds: float = 1.0,
    headers: dict[str, str] | None = None,
    opener: JsonOpener | None = None,
    expected_model_names: list[str] | None = None,
) -> dict[str, Any]:
    normalized = normalize_base_url(base_url)
    root_url = root_url_from_base_url(normalized)
    headers = headers or {}
    opener = opener or _get_json
    expected_model_names = _unique(expected_model_names or [])

    models_url = f"{normalized}/models"
    openai_models = _safe_get_json(opener, models_url, headers, timeout_seconds)
    openai_model_ids = extract_openai_model_ids(openai_models.get("json")) if openai_models["ok"] else []
    matched_model_ids = match_model_names(openai_model_ids, expected_model_names)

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
            "expected_model_names": expected_model_names,
            "matched_model_ids": matched_model_ids,
            "model_match_required": bool(expected_model_names),
            "model_match_ok": bool(matched_model_ids) if expected_model_names else None,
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
        "recommended_run_toml_backend": _recommended_config_from_probe(normalized, openai_model_ids, matched_model_ids, expected_model_names),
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


def match_model_names(discovered: list[str], expected: list[str]) -> list[str]:
    if not expected:
        return []
    expected_set = set(expected)
    return [model_name for model_name in discovered if model_name in expected_set]


def load_model_match_policy(model_toml_path: Path) -> dict[str, Any]:
    value = tomllib.loads(model_toml_path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("model"), dict):
        raise ValueError(f"model TOML has no [model] table: {model_toml_path}")
    model = value["model"]
    names: list[str] = []
    model_id = model.get("model_id")
    if isinstance(model_id, str) and model_id:
        names.append(model_id)
    for key in ["backend_model_name", "runtime_model_name", "model_name"]:
        item = model.get(key)
        if isinstance(item, str) and item:
            names.append(item)
    for key in ["backend_model_names", "runtime_model_names", "model_names"]:
        items = model.get(key)
        if isinstance(items, list):
            names.extend(item for item in items if isinstance(item, str) and item)
    return {
        "model_toml_path": str(model_toml_path),
        "model_id": model_id if isinstance(model_id, str) else None,
        "allowed_model_names": _unique(names),
        "strict": True,
    }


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


def _model_match_policy(expected_model_names: list[str] | None, model_toml_path: Path | None) -> dict[str, Any]:
    if model_toml_path is not None:
        return load_model_match_policy(model_toml_path)
    names = _unique(expected_model_names or [])
    return {
        "model_toml_path": None,
        "model_id": None,
        "allowed_model_names": names,
        "strict": bool(names),
    }


def _first_recommended_config(results: list[dict[str, Any]]) -> dict[str, Any] | None:
    for result in results:
        config = result.get("recommended_run_toml_backend")
        if isinstance(config, dict):
            return config
    return None


def _recommended_config_from_probe(base_url: str, model_ids: list[str], matched_model_ids: list[str], expected_model_names: list[str]) -> dict[str, Any] | None:
    if expected_model_names:
        if not matched_model_ids:
            return None
        model_name = matched_model_ids[0]
    else:
        if not model_ids:
            return None
        model_name = model_ids[0]
    return {
        "type": "openai_compatible",
        "provider": "local-or-vendor",
        "api_key_env": "OPENAI_API_KEY",
        "model_name": model_name,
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
