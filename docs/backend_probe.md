# Backend Probe

`llmclozestat probe-backend` helps discover an already-running local or OpenAI-compatible model server before editing `run.toml` by hand.

This command is only a discovery helper. It does not run a cloze trial and does not verify model quality.

## Why this exists

A user may already have a local server running, such as an OpenAI-compatible endpoint from LM Studio, llama.cpp server, vLLM, LiteLLM, Ollama's OpenAI-compatible endpoint, or another local gateway.

Manually finding the correct `base_url` and `model_name` is annoying. The probe command checks common lightweight endpoints and prints a suggested `[backend]` block when `/v1/models` is available.

However, discovery alone is not enough for publishable runs. A discovered runtime model must match the model identity intended for the repository or run. Otherwise a user could accidentally run a different model from the one declared in `model.toml`.

## Basic usage

```bash
llmclozestat probe-backend
```

The command scans common local OpenAI-compatible base URLs such as:

```text
http://127.0.0.1:1234/v1
http://localhost:1234/v1
http://127.0.0.1:8000/v1
http://localhost:8000/v1
http://127.0.0.1:11434/v1
http://localhost:11434/v1
```

To probe a specific endpoint only:

```bash
llmclozestat probe-backend --no-scan-defaults --base-url http://127.0.0.1:1234/v1
```

To probe multiple endpoints:

```bash
llmclozestat probe-backend \
  --no-scan-defaults \
  --base-url http://127.0.0.1:1234/v1 \
  --base-url http://127.0.0.1:8000/v1
```

## Model matching

For model-repository workflows, prefer probing with `model.toml`:

```bash
llmclozestat probe-backend \
  --model-toml model.toml
```

When `--model-toml` is provided, the probe only recommends a backend if a discovered `/v1/models` ID matches one of the allowed names derived from `[model]` metadata.

Currently accepted matching fields are:

- `model.model_id`
- optional `model.backend_model_name`
- optional `model.runtime_model_name`
- optional `model.model_name`
- optional list fields: `model.backend_model_names`, `model.runtime_model_names`, `model.model_names`

This lets a repository keep a stable `model_id` while also allowing a local server's runtime model name when it differs.

You can also pass names directly:

```bash
llmclozestat probe-backend \
  --expected-model-name qwen2.5-7b-instruct-q4_k_m
```

If a server is up but the model does not match, the command does not emit a runnable `recommended` backend. This is intentional. A wrong model is worse than no recommendation.

## What it checks

For each candidate, the command checks:

| Endpoint | Purpose |
|---|---|
| `/v1/models` | Detect OpenAI-compatible model IDs and optionally match them against repository metadata. |
| `/openapi.json` | Detect whether an OpenAPI document exists. |
| `/health` | Detect a lightweight health endpoint if provided. |
| `/api/tags` | Detect Ollama native model tags at the root server URL. |

The only endpoint used to recommend a runnable `run.toml` backend is `/v1/models`.

## Output

The command prints JSON.

If an OpenAI-compatible model list is found and any required model match passes, `recommended` contains a candidate `[backend]` config:

```json
{
  "status": "passed",
  "model_match_policy": {
    "allowed_model_names": ["example-model"],
    "strict": true
  },
  "recommended": {
    "type": "openai_compatible",
    "provider": "local-or-vendor",
    "api_key_env": "OPENAI_API_KEY",
    "model_name": "example-model",
    "base_url": "http://127.0.0.1:1234/v1"
  }
}
```

Copy the recommended values into `run.toml`.

If strict matching is enabled and a server exposes only non-matching model IDs, the result is blocked:

```json
{
  "status": "blocked",
  "recommended": null
}
```

## Run metadata

`probe-backend` only helps select a backend. The actual `run` command records what was used.

A run records at least:

- stable repository model identity: `model_id`
- runtime model name sent to the backend: `backend_model_name`
- backend kind from `model.toml`: `backend`
- provider from `run.toml`: `provider`
- backend base URL when configured: `base_url`
- quantization from `model.toml`: `quantization`

Do not record API keys or tokens.

## Authentication

If the environment variable named by `--api-key-env` is set, the probe sends it as a Bearer token.

Default:

```bash
--api-key-env OPENAI_API_KEY
```

To avoid sending a token during local probing, unset the variable in your shell or use an empty local environment.

## Timeout

The probe is intentionally shallow and uses a short timeout.

```bash
llmclozestat probe-backend --timeout-seconds 0.5
```

Do not use this command as a benchmark or latency measurement.

## Non-goals

This command does not:

- start a model server;
- download a model;
- run a cloze trial;
- verify that completions are correct;
- verify GPU usage;
- validate the full `run.toml`;
- mutate `run.toml` automatically.

Automatic `run.toml` editing may be added later, but manual copy is safer for now because backend identity and model identity are experimental conditions.
