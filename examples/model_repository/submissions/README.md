# Submissions

Place publishable run packages here.

Current standard layout:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

Future sharded layout may be:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run-shards/
    run-000001.jsonl
  summary.json
  manifest.json
```

Small examples and the current runner use `run.jsonl`. Sharded output is a future extension.

`summary.md` is not part of the standard layout. It may appear only as an explicitly copied optional artifact.

## One model rule

All submissions in this repository should use the same `model_id` as `model.toml`.

Do not submit results for another model into this repository.

## Result PR rule

A result PR should add only one submission package:

```text
submissions/<submitter_id>/<run_id>/**
```

Do not update global reports or datasets in the same PR.

## Source of truth

Raw result JSONL files are the source of truth.

`summary.json` and `reports/` are derived outputs. Optional copied artifacts such as `summary.md` are not source of truth.
