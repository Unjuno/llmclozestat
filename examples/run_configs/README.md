# Example run configs

This directory contains example `run.toml` files.

These examples are meant to help users reach a runnable state with fewer setup mistakes.

## Template probes local run

Example:

```bash
llmclozestat validate run-config --config examples/run_configs/template_probes_local.toml
```

Then, after starting a local OpenAI-compatible endpoint and setting the configured API key environment variable:

```bash
llmclozestat run --config examples/run_configs/template_probes_local.toml
```

The example points to:

```text
datasets/template_probes_v0/items.jsonl
examples/model_repository/model.toml
```

## What preflight validation checks

`validate run-config` does not call the model backend.

It checks:

- TOML can be parsed;
- required `[run]`, `[backend]`, `[prompt]`, and `[generation]` tables exist;
- referenced dataset and `model.toml` exist and pass current validators;
- item count, `trials_per_item`, and total trials can be computed;
- output submission directory is not already occupied unless `overwrite = true`;
- backend type is currently supported;
- configured API key environment variable is set, reported as a warning when missing.

## Warning vs error

A missing API key environment variable is a warning, not an error, because users may only want to inspect the config before starting the backend.

A non-empty output directory is an error when `overwrite = false`, because running would fail or risk overwriting previous data.
