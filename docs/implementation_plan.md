# Implementation Plan

This document defines the recommended implementation order for `llmclozestat`.

The goal is to avoid implementing convenience workflows before the underlying data format, validation, parser, summary, and integrity layers are stable.

## Principle

Implement from the inside out:

```text
schemas
  -> validators
  -> parser/scorer
  -> aggregation
  -> manifest integrity
  -> runner
  -> collect convenience command
  -> CI workflow
```

Do not start with long-running workers, PR automation, dashboards, or leaderboards. Those depend on the lower layers being reliable.

## Phase 0: documentation and schema baseline

Status: specification baseline exists.

Scope:

- item schema;
- result schema;
- environment schema;
- summary schema;
- manifest schema;
- model repository schema;
- smoke dataset;
- reference example package;
- model repository skeleton;
- operating model;
- validation policy;
- CI policy.

## Phase 1: item loading and item validation

Implement first because every later stage depends on trustworthy item data.

Required checks:

- JSONL parseability;
- schema-like required fields;
- `segments.length == blanks.length + 1`;
- blank IDs unique;
- blank positions consecutive from 1;
- non-empty `accepted_fills`;
- `claim_scope` present;
- item IDs unique inside dataset.

## Phase 2: deterministic parser and scorer

Implement parser/scorer before any model runner.

Scope:

- normalize output with v0 minimal normalization;
- check exact full-text match;
- perform segment-based extraction;
- classify fills as accepted / near_miss / known_wrong / wrong / parse_fail;
- compute blank-level snapshots;
- compute secondary item-level labels;
- preserve raw output exactly.

MVP extraction modes:

```text
exact_full_text
segment
```

Do not implement fallback extraction in MVP.

## Phase 3: result record writing and result validation

Once parser/scorer exists, implement result JSONL writing.

Scope:

- write one result record per trial;
- validate result JSONL;
- support `llmclozestat validate results`;
- support sharded input later, but single JSONL is enough for first implementation.

Required metadata:

- submitter_id;
- run_id;
- dataset_id;
- model_id;
- prompt_template_id;
- prompt_language;
- support_mode;
- f_shot;
- blank_rendering;
- extraction_mode;
- generation_config or generation_config_hash.

## Phase 4: aggregation and summary regeneration

Aggregation should be implemented before manifest packaging because `summary.json` is a package artifact.

Scope:

- read result JSONL;
- group by stable condition keys;
- count repeated fills without deduplication;
- compute fill distributions;
- compute diversity summaries such as unique fill count, top fill, and entropy;
- compute secondary rates such as parse-fail and strict-pass rates;
- write `summary.json`;
- support `llmclozestat aggregate`;
- support `llmclozestat validate summary`.

`summary.md` is not a standard aggregation output. Do not require it in the implementation plan. If a human-readable report is added later, it should be a separate optional reporting feature, not part of the standard submission package.

Important grouping keys:

- model_id;
- dataset_id;
- item_id;
- blank_id;
- prompt_template_id;
- prompt_language;
- support_mode;
- f_shot;
- blank_rendering;
- extraction_mode;
- generation_config_hash.

## Phase 5: manifest generation and integrity verification

Package integrity should be implemented before PR or CI automation.

Scope:

- prepare `submissions/<submitter_id>/<run_id>/`;
- copy or generate required files;
- generate `manifest.json`;
- verify per-file hashes;
- verify deterministic package hash;
- support `llmclozestat prepare-submission`;
- support `llmclozestat verify-integrity`;
- support `llmclozestat validate manifest` and `validate submission`.

Standard package layout:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

Boundary:

```text
manifest = package-level tamper detection
manifest != model authentication
```

## Phase 6: model repository validation

After package validation exists, implement model-repository validation.

Scope:

- parse `model.toml`;
- validate parsed object;
- support `llmclozestat validate model`;
- support `llmclozestat validate model-repo`;
- enforce one-model repository invariant when `model.toml` exists.

Required invariant:

```text
environment.json.model_id == model.toml.model.model_id
all result records model_id == model.toml.model.model_id
summary.json.model_id == model.toml.model.model_id
```

## Phase 7: local OpenAI-compatible runner

Only implement model execution after parser, result, summary, and manifest layers are reliable.

Scope:

- support local OpenAI-compatible chat-completion endpoints;
- allow LM Studio-style local endpoints;
- record backend/provider metadata;
- render prompt from item and prompt template;
- run trials;
- pass raw output to parser/scorer;
- write JSONL incrementally;
- write `environment.json`, `run.jsonl`, `summary.json`, and `manifest.json`.

MVP constraints:

```text
one command invocation = one model_id
one prompt condition
one dataset
single-process execution
```

No PR automation yet.

## Phase 8: collect command

`collect` is a convenience command. It should not exist until lower layers work.

Scope:

```text
run
  -> aggregate
  -> prepare-submission
  -> write manifest
  -> validate submission
```

MVP constraints:

```text
one collect command = one model = one run = one submission
```

`collect` should not push, open PRs, or update reports by default.

## Phase 9: CI workflow

Implement CI after local validators exist.

Scope:

- JSON / JSONL parse checks;
- TOML parse checks;
- schema-like validation;
- item validation;
- result validation;
- summary validation;
- manifest validation;
- submission validation;
- model repository validation where `model.toml` exists;
- result PR path restrictions.

MVP CI:

```text
pull_request:
  validate only

push to main:
  validate all
```

Report regeneration can remain manual at first.

## Phase 10: report generation and optional main-branch report updates

After CI validation is stable, add derived report generation.

Scope:

- generate `reports/run_index.csv`;
- generate `reports/blank_fills.csv`;
- generate `reports/fill_distribution.csv`;
- generate `reports/position_pass_rate.csv`;
- generate `reports/metadata.json`.

Policy:

```text
raw submissions are source of truth
reports are derived
result PRs should not update reports
```

## Explicitly out of scope for early implementation

Do not implement these before the above layers are stable:

- automatic repository creation;
- automatic fork creation;
- automatic PR creation;
- long-running multi-process worker;
- same-run parallel execution;
- distributed task leasing;
- model execution authentication;
- execution attestation;
- hosted web dashboard;
- global leaderboard.

## Recommended first implementation target

The first useful implementation target is:

```text
validate items
  + parser/scorer fixture tests
  + aggregate examples/smoke_v0/run.jsonl
  + verify examples/smoke_v0/manifest.json
```

This creates the foundation for every later command.
