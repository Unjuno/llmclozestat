# llmclozestat

`llmclozestat` is a CLI project for cloze-based statistical profiling of LLM outputs.

It asks language models to complete fill-in-the-blank items and output the completed full sentence. The tool records raw outputs, extracts filled spans, keeps one snapshot per blank, and aggregates fill distributions such as repeated fills, unique fill count, top fill, entropy, parse failure rate, and latency. Pass/fail labels are secondary interpretation aids, not the main purpose.

This is not an official leaderboard. The goal is to observe model behavior statistically through fill distributions and diversity.

## 日本語概要

`llmclozestat` は、LLMに穴埋め問題を解かせ、穴埋め後の全文を出力させることで、各blankにどの文字列を入れたか、その補完分布・多様性・偏りを記録するCLIプロジェクトです。

4択問題ではありません。A/B/C/D の選択肢を集計するのではなく、モデルが実際に補った文字列を抽出し、その分布を見ます。正解率だけを見るための仕組みではありません。

## Implementation status

This repository is still in the v0.0 design and smoke-test phase. Several commands are implemented, but most of them are intentionally narrow MVP implementations rather than full benchmark infrastructure.

Currently implemented CLI commands:

- `version`
- `run` minimal local OpenAI-compatible runner from a TOML config; prints human-readable progress to stderr by default, supports minimal retry policy, and retains backend call failures as trial-level `parse_fail` result records instead of silently dropping them
- `validate run-config` preflight validation for `run.toml` without calling the model backend
- `validate items` minimal item JSONL validation
- `validate environment` minimal environment JSON validation
- `validate results` minimal result JSONL consistency validation
- `aggregate` minimal result JSONL to summary JSON aggregation; validates input by default and supports `--no-validate-input` for explicit scratch/debug use
- `validate summary` minimal summary JSON validation
- `prepare-submission` minimal source validation, artifact copy, and manifest writing
- `validate manifest` minimal manifest JSON validation with optional file/package hash verification
- `validate submission` minimal local submission package integrity, semantic identity, and regenerated-summary validation
- `verify-integrity` minimal local submission package integrity, semantic identity, and regenerated-summary verification
- `validate model` minimal `model.toml` validation
- `validate model-repo` minimal one-model repository validation
- `report` minimal CSV report generation from submission summaries

Currently implemented library core:

- strict-v0 parser/scorer pure function core
- result-record assembly helper
- backend failure result-record helper
- runner progress callback helper
- run-config preflight validation helper
- minimal runner retry helper
- environment JSON validation helper
- summary aggregation helper
- summary JSON validation core
- manifest JSON validation helper
- file SHA-256 and canonical package hash verification helper
- prepare-submission package helper with source artifact validation
- submission semantic identity checker for `environment.json`, `run.jsonl`, and `summary.json`
- regenerated summary checker for `summary.json` against `run.jsonl`
- model metadata and model-repository validation helpers
- minimal report generation helpers
- local OpenAI-compatible runner helper

Still design targets:

- `collect`
- full JSON Schema execution for every schema
- sharded and multi-run aggregation
- signature / ledger support
- hosted dashboard or leaderboard

Use the current documentation as the implementation specification, not as a claim that the full CLI already works.

For a detailed implemented/specified/undefined breakdown, see `docs/status_matrix.md`.

## Operating model

`llmclozestat` is intended to be a normal local CLI tool.

The expected workflow is:

```text
git clone
  -> install CLI locally
  -> choose a dataset
  -> preflight-check run.toml
  -> run against a local or OpenAI-compatible model endpoint
  -> write a submission package under submissions/
  -> commit or open a PR when results should be preserved
```

Local scratch outputs may go under `results/`, which is ignored by Git. Shareable result packages should be prepared under `submissions/<submitter_id>/<run_id>/` and committed or submitted by pull request.

For scalable result collection, the preferred long-term data layout is:

```text
one model repository = one model identity
one collect command = one model = one run = one submission
one result PR = one submission package
```

See `docs/operating_model.md` for model-repository, fixed-condition, PR, CI, report, and storage policies.

Model-specific data repositories should use `model.toml`; see `docs/model_repository.md`, `docs/model_repository_usage.md`, and `schemas/model.schema.json`.

Submitter and run identifiers should follow `docs/submitter_identity.md` so repeated runs from the same user and different machines do not collide.

## Current repository focus

The repository currently contains:

- item/result/environment/summary/manifest/model schemas;
- one-item `smoke_v0` dataset;
- small legacy `seed_probes_v0` dataset for early probe-template validation;
- small multi-blank `template_probes_v0` dataset for current diagnostic template shape;
- parser/scorer and result-format specifications;
- fill-class policy;
- fill-distribution-first design note;
- probe-design taxonomy and item authoring policy;
- fixture policy and parser/result/summary aggregation fixtures;
- minimal `validate items`, `validate environment`, and `validate results` commands;
- minimal `validate run-config` command;
- minimal `run` command for OpenAI-compatible local or remote endpoints;
- minimal progress output and retry behavior in `run`;
- minimal backend failure result-record retention in `run`;
- minimal `aggregate` command with input validation enabled by default;
- minimal `validate summary` command;
- minimal `prepare-submission` command with source artifact validation;
- minimal `validate manifest` command;
- minimal `validate submission` command with manifest, hash, path, semantic identity, and regenerated-summary checks;
- minimal `verify-integrity` command;
- minimal `validate model` and `validate model-repo` commands;
- minimal `report` command;
- strict-v0 parser/scorer core;
- result-record assembly helper;
- summary aggregation helper;
- summary validation helper;
- package-level integrity design, manifest generation, and minimal verification core.

The first dataset, `smoke_v0`, is intentionally small. It is for validating the pipeline and collecting local probe statistics, not for broad model evaluation.

## Core idea

```text
multi-blank cloze item
  -> completed sentence output
  -> fill extraction
  -> one blank-level snapshot per blank
  -> repeated fill distribution
  -> diversity and tendency profile
  -> model behavior comparison
```

The primary data is not a single correct/incorrect score. The primary data is the distribution of strings a model fills into each blank under fixed conditions.

Repeated fills are counted. If a model gives the same fill at the same blank multiple times, those repetitions are treated as evidence of a systematic tendency, not as duplicates to remove. This applies to expected fills, unexpected fills, known-wrong fills, and parse failures.

`accepted_fills`, `near_miss_fills`, `known_wrong_fills`, `content_pass`, and `strict_pass_rate` are secondary interpretation aids. They can help anchor known fills, but they are not the center of the project.

Backend call failures are also retained as trial-level observations. The runner retries backend calls according to `[retry]` before writing a failure record. A final backend failure record uses `trial_status = "backend_error"`, `backend_error`, empty `raw_output`, `extraction_mode = "segment"`, and blank-level `parse_fail` entries so the denominator is not silently reduced.

The `run` command prints human-readable progress to stderr by default. The final machine-readable JSON result remains on stdout. Use `--no-progress` to silence progress output for scripted runs.

Minimal retry config:

```toml
[retry]
max_attempts = 3
retry_delay_seconds = 0.5
backoff_factor = 2.0
```

`max_attempts` defaults to `1`; no retry is performed unless the table is configured.

## Required result metadata

Result records must preserve the experimental conditions needed for later re-aggregation.

Important fields include:

- `prompt_template_id`
- `prompt_language`
- `support_mode`
- `f_shot`
- `blank_rendering`
- `extraction_mode`
- `generation_config` or `generation_config_hash`
- `dataset_sha256`
- `condition_hash`
- `experiment_hash`

These fields prevent prompt changes, blank rendering changes, fallback extraction, dataset changes, or generation parameter differences from being mistaken for model behavior differences.

## Integrity boundary

`manifest.json` is for package-level tamper detection of publishable submissions. It can detect later changes to submitted files. It does not verify model execution.

`manifest.json` is required for publishable submissions under `submissions/<submitter_id>/<run_id>/`. Local scratch results under `results/` may omit it, but they should be treated as unverified.

Current minimal commands:

```bash
llmclozestat validate run-config --config run.toml
llmclozestat run --config run.toml
llmclozestat run --config run.toml --no-progress
llmclozestat validate environment --input results/smoke/environment.json
llmclozestat validate results --input results/smoke/run.jsonl
llmclozestat aggregate --input results/smoke/run.jsonl --out results/smoke/summary.json
llmclozestat validate summary --input results/smoke/summary.json

llmclozestat prepare-submission \
  --submitter-id local-user \
  --run-id smoke-v0-local-run \
  --environment-json results/smoke/environment.json \
  --run-jsonl results/smoke/run.jsonl \
  --summary-json results/smoke/summary.json \
  --out-dir submissions/local-user/smoke-v0-local-run

llmclozestat validate manifest --input submissions/local-user/smoke-v0-local-run/manifest.json --verify-files
llmclozestat validate submission --path submissions/local-user/smoke-v0-local-run
llmclozestat verify-integrity --path submissions/local-user/smoke-v0-local-run
```

`aggregate` validates `run.jsonl` before writing `summary.json` by default. Use `--no-validate-input` only for scratch/debug work where an invalid or incomplete JSONL file is intentionally being inspected.

`prepare-submission` validates the source `environment.json`, `run.jsonl`, and `summary.json` before copying them by default. Use `--no-validate-sources` only for scratch/debug packaging, not for publishable submissions.

`validate submission` and `verify-integrity` require `environment.json`, `run.jsonl`, and `summary.json` to be listed in `manifest.json`, verify their file hashes, check that `submitter_id`, `run_id`, `dataset_id`, `dataset_sha256`, `condition_hash`, `experiment_hash`, and `model_id` agree across artifacts, and verify that `summary.json` matches a regenerated summary from `run.jsonl`.

## What this is not

- Not a four-choice benchmark.
- Not an official leaderboard.
- Not a verifier for model execution.
- Not an LLM-judge scoring framework.
- Not a web dashboard.
- Not primarily a right/wrong benchmark.

## Initial datasets

See:

- `datasets/smoke_v0/items.jsonl`
- `datasets/smoke_v0/README.md`
- `datasets/seed_probes_v0/items.jsonl`
- `datasets/seed_probes_v0/README.md`
- `datasets/template_probes_v0/items.jsonl`
- `datasets/template_probes_v0/README.md`

`smoke_v0` is the one-item pipeline smoke dataset.

`seed_probes_v0` is a small historical seed dataset for validating early cloze-probe examples across several probe families. It is not a benchmark and must not be used for leaderboard-style claims. Its single-blank items are legacy seed examples, not the target shape for future diagnostic probes.

`template_probes_v0` is the current multi-blank template dataset for observing blank-level fill distributions and model completion tendencies. It is not a benchmark and must not be used for leaderboard-style claims.

## Reference example package

See:

- `examples/smoke_v0/README.md`
- `examples/smoke_v0/environment.json`
- `examples/smoke_v0/run.jsonl`
- `examples/smoke_v0/summary.json`
- `examples/smoke_v0/summary.md`
- `examples/smoke_v0/manifest.json`

This example is schema-compliant and intended as a fixture for implementing validation, parser/scorer output, aggregation, and manifest verification.

It is not a real benchmark result.

## Model repository example skeleton

See:

- `examples/model_repository/README.md`
- `examples/model_repository/model.toml`
- `examples/model_repository/DATA_LICENSE.md`
- `examples/model_repository/datasets/pinned/README.md`
- `examples/model_repository/datasets/pinned/.gitkeep`
- `examples/model_repository/submissions/README.md`
- `examples/model_repository/submissions/.gitkeep`
- `examples/model_repository/reports/README.md`
- `examples/model_repository/reports/.gitkeep`

This skeleton can be copied into a separate model-specific data repository.

It is not a real measured model repository.

## Result accumulation

The repository may collect community or personal run results through ordinary Git commits or pull requests.

Recommended publishable layout:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

This is self-reported measurement data. For large or repeated result collection, prefer a separate model repository and keep this core repository focused on the CLI, schemas, documentation, smoke data, and small examples.

## Documentation

- `docs/fill_distribution_first.md` — fill-distribution-first project principle
- `docs/research_plan.md` — research and evaluation plan
- `docs/research_rationale.md` — research value and diagnostic comparison rationale
- `docs/conceptual_model.md` — conceptual model and scoring design
- `docs/design.md` — project design and scope
- `docs/probe_design.md` — probe taxonomy and item authoring policy
- `docs/status_matrix.md` — implemented/specified/undefined status matrix
- `docs/current_status_notes.md` — temporary implementation-boundary notes pending status-matrix synchronization
- `docs/summary_scope.md` — single-run summary policy and future aggregate-report separation
- `docs/operating_model.md` — model-repository, fixed-condition, PR, CI, report, and storage policies
- `docs/model_repository.md` — model.toml metadata and one-model repository rules
- `docs/model_repository_usage.md` — practical model repository setup and changing-model guide
- `docs/ci_policy.md` — CI validation, PR classification, report generation, and size policy
