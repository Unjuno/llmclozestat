# Validation Design

This document defines validation responsibilities for `llmclozestat`.

Validation is separate from scoring. Validation checks whether data can be trusted structurally enough to run or aggregate. Scoring and aggregation describe model behavior after valid run records exist.

## Validation layers

Validation should be layered:

```text
schema validation
  -> cross-field validation
  -> dataset-level validation
  -> result-level validation
  -> environment validation
  -> summary validation
  -> manifest validation
  -> model repository validation
  -> submission package validation
  -> package integrity validation
```

Each layer should report either `ERROR`, `WARNING`, or `INFO`.

## Severity levels

### ERROR

An error means the file should not be used.

Examples:

- invalid JSON or JSONL;
- missing required fields;
- `segments.length != blanks.length + 1`;
- empty `accepted_fills`;
- duplicate `blank_id` inside an item;
- invalid `fill_class`;
- result record missing `submitter_id` or `run_id`;
- publishable submission missing `manifest.json`;
- manifest hash mismatch;
- summary cannot be regenerated from raw results;
- current-schema item missing `claim_scope`;
- one-model submission contains more than one `model_id`;
- submission path `submitter_id` or `run_id` does not match package metadata.

### WARNING

A warning means the file can be used, but interpretation may be weak or risky.

Examples:

- `claim_scope` is missing in explicitly declared legacy data;
- `expected_error_patterns` is missing;
- multilingual variant has `equivalence_level = adapted`;
- `seed` is null;
- `backend_version` is missing;
- `hardware` is missing;
- dataset has only one item;
- low number of trials;
- local scratch results do not have `manifest.json`;
- optional copied artifacts such as `summary.md` are present but not used as source of truth;
- blank-level `fill_class = format_fail` appears in v0 data without an explicit later policy.

### INFO

Info is non-problematic metadata.

Examples:

- number of items loaded;
- number of variants per probe;
- number of languages;
- number of trials;
- number of submitters;
- number of excluded runs;
- integrity status such as `manifest_verified` or `unverified_local_result`.

## Item validation

Input:

```text
datasets/<dataset_id>/items.jsonl
```

Validation should check:

- JSONL parseability;
- each line is a JSON object;
- required item fields;
- `segments.length == blanks.length + 1`;
- `blank_id` values are unique inside an item;
- `position` values are unique inside an item;
- `position` values are consecutive starting at 1;
- every `accepted_fills` list is non-empty;
- every `expected_full_texts` entry is non-empty;
- every blank with `depends_on` references an existing earlier blank;
- `accepted_fills`, `near_miss_fills`, and `known_wrong_fills` do not contain duplicate normalized values;
- `item_id` is unique inside the dataset;
- `variant_id` is unique inside the dataset.

For each item, validators may reconstruct at least one expected full text from:

```text
segments + accepted_fills
```

For multi-blank items, full reconstruction may use the first accepted fill of each blank. This is a structural check, not a correctness proof.

## Result validation

Input:

```text
run.jsonl
```

Future sharded input:

```text
run-shards/*.jsonl
```

Validation should check:

- JSONL parseability;
- each line is a JSON object;
- selected required result fields;
- `blank_results` is non-empty;
- each `blank_id` appears only once per result record;
- `item_partial_score` is in `[0, 1]`;
- `item_strict_pass` is true only if all blank `content_pass` values are true, `instruction_following_pass` is true, and `item_format_pass` is true;
- `parse_fail = true` implies `blank_parse_pass = false`;
- `blank_parse_pass = false` should usually imply `extracted_fill = null`;
- `content_pass = true` should imply `fill_class = accepted` unless later policy allows exceptions;
- `fill_class = near_miss` must not imply `content_pass = true` in v0;
- `extraction_mode` is one of the supported modes;
- v0 result records should use only `exact_full_text` or `segment` extraction;
- `support_mode = zero` implies `f_shot = 0`;
- `prompt_language`, `prompt_template_id`, `f_shot`, and `blank_rendering` are present and stable within a comparable run;
- `trial_id` is positive;
- repeated result identity tuples are either rejected or reported.

Recommended result identity tuple:

```text
submitter_id
+ run_id
+ dataset_id
+ model_id
+ item_id
+ trial_id
+ prompt_template_id
+ prompt_language
+ support_mode
+ f_shot
+ blank_rendering
+ extraction_mode
+ generation_config_hash
```

## Environment validation

Input:

```text
environment.json
```

Validation should check:

- `submitter_id` matches the submission path when a package path is known;
- `run_id` matches the submission path when a package path is known;
- `dataset_id` matches result records;
- `model_id` matches result records;
- `backend` and `provider` match result records;
- `prompt_template_id`, `prompt_language`, `support_mode`, `f_shot`, and `blank_rendering` match result records;
- `generation_config` is consistent with result records;
- `parser_config.extraction_modes_enabled` is compatible with result `extraction_mode` values.

Missing fields such as `seed`, `backend_version`, `quantization`, or `hardware` should usually be warnings, not errors.

## Summary validation

Input:

```text
summary.json
```

Schema validity is not enough because `summary.json` is derived data.

Validation should check:

- `submitter_id`, `run_id`, `dataset_id`, and `model_id` match the source result records when source results are available;
- `n_trials` matches the source result records when source results are available;
- group keys are stable and include prompt/parser/generation grouping fields;
- group-level `fill_distribution` is an array of entries with `extracted_fill`, `fill_key`, `count`, `rate`, and `fill_class`;
- parse-fail entries with `extracted_fill = null` use `fill_key = "__PARSE_FAIL__"` unless a later policy defines another sentinel;
- group-level `fill_distribution` counts and rates match raw extracted fills;
- `unique_fill_count`, `top_fill`, `top_wrong_fill`, and `mean_entropy` match regenerated aggregation when implemented.

If `summary.json` does not match regenerated aggregation, treat it as an error for publishable submissions.

## Manifest validation

Input:

```text
manifest.json
```

Validation should check:

- `submitter_id` and `run_id` match the submission path and `environment.json`;
- every listed file exists;
- listed paths are relative and do not escape the submission directory;
- each listed `sha256` matches the actual file content;
- `package_hash` matches the deterministic package hash calculation defined in `docs/integrity.md`;
- `manifest.json`, `signature.json`, and `ledger_receipt.json` are excluded from the v0 package hash input;
- `size_bytes`, if present, is not included in the v0 package hash input.

`manifest.json` verifies package files. It does not authenticate model execution.

## Model repository validation

Input:

```text
model.toml
```

Validation should check:

- `policy.one_model_repo = true`;
- `model.model_id` is filesystem- and URL-friendly;
- every submission in the model repository uses `model.model_id`;
- every `environment.json.model_id` matches `model.model_id`;
- all result records in every submission use `model.model_id`;
- `allow_mixed_model_ids = true` is unsupported in MVP unless explicitly allowed by a future policy.

`model.toml` is provenance metadata. It does not prove model execution authenticity.

## Submission package validation

Input:

```text
submissions/<submitter_id>/<run_id>/
```

Standard publishable submissions must contain:

```text
environment.json
run.jsonl
summary.json
manifest.json
```

Future sharded submissions may replace `run.jsonl` with:

```text
run-shards/*.jsonl
```

`summary.md` is not required. If present, it is an optional copied artifact and not a source of truth.

Local scratch results under `results/` may omit `manifest.json`, but such results must be treated as unverified and should not be described as integrity-checked.

### One-model submission policy

MVP submissions should contain exactly one model identity.

The validator should check:

- all result records have the same `model_id`;
- `environment.json.model_id` matches all result records;
- if `model.toml` exists in a model repository, `model.toml.model.model_id` matches the submission model ID;
- a submission package does not mix unrelated quantization or backend identities unless a future policy explicitly allows it.

### Submitter and run identity policy

Required checks:

- path `<submitter_id>` matches `environment.json.submitter_id`;
- path `<run_id>` matches `environment.json.run_id`;
- all result records use the same `submitter_id` and `run_id`;
- `summary.json.submitter_id` and `summary.json.run_id` match `environment.json`;
- `manifest.json.submitter_id` and `manifest.json.run_id` match `environment.json`;
- `submitter_id` is a safe lowercase slug;
- the submission path should be new relative to the base branch.

### Package checks

The validator should check:

- required files exist;
- either `run.jsonl` or at least one future `run-shards/*.jsonl` file exists;
- all result records use comparable prompt, parser, and generation metadata unless intentionally grouped by a future policy;
- `summary.json` can be regenerated from result JSONL, or at least declares how it was generated;
- `manifest.json` exists for publishable submissions;
- every file listed in `manifest.json` exists;
- every listed file hash matches;
- `package_hash` matches the deterministic package hash calculation.

If `summary.json` does not match regenerated aggregation, treat it as an error for submission review.

If `manifest.json` is missing from a publishable submission, treat it as an error. If it is missing from local scratch results, report a warning or info status such as `unverified_local_result`.

## CLI command examples

```bash
llmclozestat validate items --dataset datasets/smoke_v0/items.jsonl
llmclozestat validate results --input results/example/run.jsonl
llmclozestat validate environment --input submissions/example/run/environment.json
llmclozestat validate summary --input submissions/example/run/summary.json
llmclozestat validate manifest --input submissions/example/run/manifest.json --package-dir submissions/example/run
llmclozestat validate model --input model.toml
llmclozestat validate model-repo --path .
llmclozestat validate submission --path submissions/<submitter_id>/<run_id>
llmclozestat verify-integrity --path submissions/<submitter_id>/<run_id>
```

## Validation output format

Validation should be machine-readable and human-readable.

Recommended JSON output:

```json
{
  "status": "failed",
  "errors": [
    {
      "code": "segments_blanks_mismatch",
      "message": "segments.length must equal blanks.length + 1",
      "path": "datasets/smoke_v0/items.jsonl:1"
    }
  ],
  "warnings": [],
  "info": [
    {"code": "item_count", "message": "Loaded 1 item"}
  ]
}
```

## Design rule

Validation must not silently fix data.

It may suggest repairs, but raw dataset and result files should only be changed by explicit user action.
