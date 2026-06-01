# CLI Usage

`llmclozestat` is designed as a local-first CLI.

Users clone the repository, run models locally or through an OpenAI-compatible endpoint, record raw JSONL, aggregate `summary.json`, and optionally prepare a Git submission package.

## Implementation status

This document describes the current v0.0 smoke-test CLI surface. Implemented commands are narrow MVP implementations unless marked otherwise.

Implemented commands:

- `version`: print package version.
- `run`: TOML-configured runner for OpenAI-compatible chat-completion backends; prints progress to stderr by default; supports minimal backend retry policy; retains final backend call failures as trial-level parse-fail records.
- `validate run-config`: preflight validation for `run.toml` without calling the model backend.
- `validate items`: item JSONL validation.
- `validate environment`: environment JSON validation.
- `validate results`: result JSONL consistency validation.
- `aggregate`: single-result-JSONL to `summary.json` aggregation; validates input by default.
- `validate summary`: summary JSON validation.
- `prepare-submission`: validates source artifacts, copies them into a submission package, and writes a manifest.
- `validate manifest`: validates manifest shape and optionally verifies file/package hashes.
- `validate submission`: validates local package integrity, path identity, artifact identity, and regenerated summary consistency.
- `verify-integrity`: same local package integrity path as `validate submission`.
- `validate model`: minimal `model.toml` validation.
- `validate model-repo`: minimal one-model repository validation.
- `report`: minimal CSV report generation from submission summaries.

Still design targets:

- `collect`
- full JSON Schema execution for every schema
- sharded and multi-run aggregation
- automated PR/report workflows
- signatures or ledger anchoring

## Target workflow

```text
git clone
  -> install CLI locally
  -> choose or pin a dataset
  -> validate run.toml
  -> run locally
  -> write environment.json, run.jsonl, summary.json, manifest.json
  -> validate submission integrity
  -> commit or open a pull request
```

## Run command

```bash
llmclozestat run --config run.toml
```

The command prints human-readable progress to stderr by default and prints the final machine-readable JSON result to stdout.

To silence progress output:

```bash
llmclozestat run --config run.toml --no-progress
```

The run config is TOML. The implemented runner reads:

- `[run]`
- `[backend]`
- `[prompt]`
- `[generation]`
- optional `[parser]`
- optional `[retry]`
- `model.toml`, selected by `run.model_toml` or defaulting to `model.toml`

Current scope:

```text
one config file
one dataset JSONL
one model identity
one prompt condition
single-process execution
OpenAI-compatible chat completions backend
writes environment.json, run.jsonl, summary.json, manifest.json
prints progress events to stderr by default
retries backend calls according to [retry]
keeps final backend call failures as trial-level result records
```

Backend failure behavior after all retry attempts fail:

```text
trial_status = backend_error
backend_error.type = exception class name
backend_error.message = sanitized single-line message
raw_output = ""
normalized_output = ""
extraction_mode = segment
blank_results[*].fill_class = parse_fail
blank_results[*].parse_fail = true
instruction_following_pass = false
item_format_pass = false
item_strict_pass = false
item_partial_score = 0.0
backend_attempts = retry.max_attempts
```

This keeps failed trials in the denominator instead of silently reducing `n_trials`.

## Validate run config

```bash
llmclozestat validate run-config --config run.toml
```

Preflight validation checks the config file, referenced dataset, referenced `model.toml`, output directory policy, and selected backend settings without calling the model backend.

## Minimal config shape

```toml
[run]
submitter_id = "local-user"
run_id = "smoke_v0-20260527T143012Z-a7f3c9"
dataset_path = "datasets/smoke_v0/items.jsonl"
trials_per_item = 1
output_dir = "submissions"
overwrite = false
model_toml = "model.toml"

[backend]
type = "openai_compatible"
provider = "local"
api_key_env = "OPENAI_API_KEY"
base_url = "http://localhost:1234/v1"
model_name = "local-model"

[prompt]
prompt_template_id = "fill_full_sentence_v1.ja"
prompt_language = "ja"
support_mode = "zero"
f_shot = 0
blank_rendering = "（　　　）"

[generation]
temperature = 0
top_p = 1.0
seed = 1
max_tokens = 64
stop = []

[parser]
normalization = "v0_minimal"
extraction_modes_enabled = ["exact_full_text", "segment"]
fallback_extraction_enabled = false

[retry]
max_attempts = 3
retry_delay_seconds = 0.5
backoff_factor = 2.0
```

Retry defaults when `[retry]` is omitted:

```text
max_attempts = 1
retry_delay_seconds = 0.0
backoff_factor = 1.0
```

## Validation commands

```bash
llmclozestat validate items --dataset datasets/smoke_v0/items.jsonl
llmclozestat validate environment --input submissions/local-user/run-id/environment.json
llmclozestat validate results --input submissions/local-user/run-id/run.jsonl
llmclozestat validate summary --input submissions/local-user/run-id/summary.json
```

These commands return JSON validation results and exit with code `1` when errors are present.

## Aggregate command

```bash
llmclozestat aggregate \
  --input submissions/local-user/run-id/run.jsonl \
  --out submissions/local-user/run-id/summary.json
```

By default, `aggregate` validates `run.jsonl` before writing `summary.json`. Use `--no-validate-input` only for scratch/debug inspection.

Current scope:

```text
one input result JSONL file
one output summary JSON file
blank-level fill_distribution
parse failures represented with __PARSE_FAIL__
repeated fills counted without deduplication
```

Current limitations:

```text
no multi-file or sharded input
no exclusion filters
no summary.md generation
no report regeneration inside aggregate
no manifest writing inside aggregate
```

## Prepare submission command

Standard publishable package:

```bash
llmclozestat prepare-submission \
  --submitter-id local-user \
  --run-id smoke_v0-20260527T143012Z-a7f3c9 \
  --environment-json results/smoke/environment.json \
  --run-jsonl results/smoke/run.jsonl \
  --summary-json results/smoke/summary.json \
  --out-dir submissions/local-user/smoke_v0-20260527T143012Z-a7f3c9
```

The standard publishable directory contains:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

Current behavior:

```text
validates source environment.json, run.jsonl, and summary.json by default
copies source artifacts
optionally copies summary.md only when explicitly provided
writes manifest.json by default
verifies generated manifest by default
rejects non-empty output directories unless --overwrite is passed
```

`summary.md` is an optional copied artifact only. It is not generated by `run` or `aggregate`, and it is not part of the standard publishable layout.

`prepare-submission` does not itself regenerate `summary.json` from `run.jsonl`. That regenerated-summary consistency check is performed by `validate submission` and `verify-integrity`.

## Validate manifest / submission / integrity

```bash
llmclozestat validate manifest \
  --input submissions/local-user/run-id/manifest.json \
  --verify-files

llmclozestat validate submission --path submissions/<submitter_id>/<run_id>
llmclozestat verify-integrity --path submissions/<submitter_id>/<run_id>
```

These commands verify:

```text
manifest.json exists
manifest shape is valid enough for v0
listed files exist and are regular files
listed file SHA-256 values match raw bytes
canonical package_hash matches manifest contents
manifest submitter_id and run_id match the package path
environment.json, run.jsonl, and summary.json identity fields agree
summary.json matches a regenerated summary from run.jsonl
```

These commands do not verify model execution.

## Model commands

```bash
llmclozestat validate model --input model.toml
llmclozestat validate model-repo --path .
```

`validate model-repo` checks `model.toml` and local submission artifacts against the one-model repository policy when submissions are present.

## Report command

```bash
llmclozestat report \
  --submissions-dir submissions \
  --out-dir reports
```

Current output:

```text
reports/run_index.csv
reports/blank_fills.csv
```

Reports are derived artifacts. Raw submissions remain the source of truth.

## Collect command

`collect` is a future convenience command. It should run exactly one model under one condition and produce one submission package.

Recommended MVP constraint:

```text
one collect command = one model = one run = one submission
```

`collect` may later support PR-oriented modes, but push and pull-request creation should be explicit. The MVP may stop at generating a validated local submission package.

`collect` should not mix multiple model identities in one submission package.

## Submitter and run identity defaults

`submitter_id` and `run_id` are provenance fields for filtering, conflict avoidance, and re-aggregation.

Recommended defaults:

```text
submitter_id = explicit CLI argument, or lowercase GitHub username when safely detected
run_id = <dataset_id>-<UTC timestamp>-<random suffix>
```

The CLI should not silently reuse an existing `run_id`. If the target output directory already exists, the command should fail unless an explicit later resume or overwrite option is provided.

Multiple machines owned by the same user should use the same `submitter_id` and different automatically generated `run_id` values.

See `docs/submitter_identity.md` for the full policy.

## Required run metadata

The run command should make these values explicit or derive them safely:

- `submitter_id`
- `run_id`
- `dataset_id`
- `model_id`
- `model_source`
- `quantization`
- `backend`
- `backend_version`
- `provider`
- `prompt_template_id`
- `prompt_language`
- `support_mode`
- `f_shot`
- `blank_rendering`
- `parser_config`
- `extraction_mode`
- `temperature`
- `top_p`
- `seed`
- `max_tokens`
- `context_window`
- `repeat_penalty`
- `stop`

`prompt_template_id`, `prompt_language`, `support_mode`, `f_shot`, and `blank_rendering` are experimental conditions. They must be preserved so prompt changes are not mistaken for model behavior differences.

`extraction_mode` is required in result records. v0 should use only `exact_full_text` or `segment`; fallback extraction modes must not be mixed into v0 aggregates without grouping by extraction mode.

## Repository-retained data

The repository should retain:

- canonical datasets under `datasets/`;
- documentation under `docs/`;
- shareable submitted result packages under `submissions/`;
- examples and schemas when added.

The repository should not retain local scratch outputs under `results/`.

For large or repeated result collection, prefer separate model repositories. A model repository should contain results for one model identity and use the same submission package format.

## Local-first rule

The CLI should work without any hosted service controlled by this project.

A user should be able to:

1. clone the repository;
2. run a local or OpenAI-compatible model endpoint;
3. collect local raw JSONL;
4. aggregate locally;
5. decide whether to commit or submit results.

This keeps the tool simple and keeps hosted infrastructure out of scope.

Package-level manifest hashing is allowed because it only detects later package tampering.
