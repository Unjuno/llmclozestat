# Prepare Submission

`prepare-submission` assembles a publishable single-run submission directory.

## Standard input

```text
environment.json
run.jsonl
summary.json
submitter_id
run_id
```

`summary.md` is not standard input. It may be copied only when explicitly provided as an optional artifact.

## Standard output

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

`manifest.json` records package file hashes. It supports package-level tamper detection only; it does not prove model execution.

## Standard command

```bash
llmclozestat prepare-submission \
  --submitter-id local-user \
  --run-id smoke_v0-20260527T143012Z-a7f3c9 \
  --environment-json results/smoke/environment.json \
  --run-jsonl results/smoke/run.jsonl \
  --summary-json results/smoke/summary.json \
  --out-dir submissions/local-user/smoke_v0-20260527T143012Z-a7f3c9
```

## Optional copied artifact

The command may accept `--summary-md` for an already existing file, but `run` and `aggregate` do not generate `summary.md`.

Therefore:

```text
summary.md is optional
summary.md is not part of the standard layout
summary.md must not be required by publishable package instructions
```

## Safety rules

The command must not silently overwrite an existing submission directory.

If the target directory already exists, fail unless an explicit overwrite policy is selected.

The command should create parent directories when needed.

## Preserve mistakes and failed artifacts

Do not delete failed outputs, rejected intermediate files, or notes about earlier mistakes merely because a later corrected artifact exists.

Mistakes are useful diagnostic data for:

```text
implementation debugging
CI regression analysis
validator design
reproducibility review
```

For publishable submissions, keep the package minimal and validated. Put non-publishable diagnostics elsewhere, such as `results/<run_id>/notes.md` or `results/<run_id>/failed/`.

## Validation expectation

Before preparing a publishable package, users should run:

```bash
llmclozestat validate environment --input results/smoke/environment.json
llmclozestat validate results --input results/smoke/run.jsonl
llmclozestat validate summary --input results/smoke/summary.json
```

After preparing the package, users should run:

```bash
llmclozestat validate submission --path submissions/<submitter_id>/<run_id>
llmclozestat verify-integrity --path submissions/<submitter_id>/<run_id>
```

`validate submission` and `verify-integrity` perform cross-file identity and regenerated-summary checks.

## Future package layout

For larger runs, a later version may support sharded raw outputs:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run-shards/
    run-000001.jsonl
    run-000002.jsonl
  summary.json
  manifest.json
```

Sharded output is not part of the current runner.
