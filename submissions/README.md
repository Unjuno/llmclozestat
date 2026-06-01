# Submissions

This directory is for shareable result packages produced by local CLI runs.

The expected workflow is:

```text
git clone
  -> run llmclozestat locally
  -> accumulate raw JSONL under results/
  -> aggregate summary.json
  -> copy or prepare a clean package under submissions/<submitter_id>/<run_id>/
  -> commit or open a pull request
```

## Layout

Standard layout:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

`summary.md` is not part of the standard layout. It may appear only as an explicitly copied optional artifact.

## Why submitter and run IDs matter

Submission paths intentionally include `<submitter_id>` and `<run_id>`.

This is not authentication. It is provenance metadata for later analysis.

Keeping submitter and run boundaries makes it possible to:

- aggregate all submissions;
- filter by submitter;
- exclude a suspicious or broken submitter later;
- compare repeated runs by the same submitter;
- identify environment-specific anomalies;
- re-aggregate without modifying raw logs.

If a submitter is later found to be unreliable, analysis tools should be able to exclude that submitter's directory from aggregate reports.

## Meaning

Submissions are self-reported measurement logs. They are useful for comparison and analysis, but they are not authenticated proof that a claimed model produced the output.

## What to include

### environment.json

Record enough information to understand how the run was produced and preserve comparison conditions.

### run.jsonl

Raw trial records. This is the primary artifact.

Recommended record-level provenance fields:

- `submitter_id`
- `run_id`
- `dataset_id`
- `model_id`
- `backend`
- `provider`
- `probe_id`
- `variant_id`
- `language`
- `item_id`
- `trial_id`

### summary.json

Machine-readable aggregate summary derived from `run.jsonl`.

### manifest.json

Package-level file hash manifest. It detects later file changes but does not prove model execution.

## Optional files

Optional copied artifacts such as `summary.md` may be present only when explicitly supplied. They must not be required by standard submission instructions.

## Review rule

Do not edit `run.jsonl` by hand to improve apparent results. This repository does not verify honesty, but analysis becomes useless if submitted logs are manually curated.
