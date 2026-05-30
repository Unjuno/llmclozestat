# Example Model Repository

This directory is a copyable skeleton for a model-specific `llmclozestat` data repository.

It is not a real measured model repository.

## Rule

```text
one model repository = one model identity
```

Do not mix unrelated models in one model repository.

Once a repository contains real submissions, do not change `model.model_id` to another model. Create a new repository instead.

## Files

```text
model.toml
README.md
DATA_LICENSE.md

datasets/
  pinned/

submissions/
reports/
```

## Recommended use

Use the base `llmclozestat` project as the tool and dataset source. Use a model repository only for model metadata and accumulated run outputs.

```text
base project:
  CLI
  validators
  dataset definitions
  example run configs

model repository:
  model.toml
  submissions/
  reports/
```

Do not copy the CLI implementation into every model repository.

## First setup

1. Create a new GitHub repository for one model.
2. Copy this directory's contents into that repository.
3. Edit `model.toml` for the measured model.
4. Keep `submissions/` and `reports/` under version control.
5. Do not commit API keys, local backend logs, caches, or model weight files.

## Run workflow

From a checked-out `llmclozestat` project, run against the model repository's `model.toml` and an output directory inside the model repository.

Minimal workflow:

```bash
llmclozestat validate model --input /path/to/model-repo/model.toml
llmclozestat validate run-config --config /path/to/run.toml
llmclozestat run --config /path/to/run.toml
```

The `run` command prints progress to stderr while trials are running. Keep progress enabled unless you are scripting around stdout JSON.

After a successful run, commit the new submission package from the model repository:

```bash
cd /path/to/model-repo
git status
git add submissions/
git commit -m "Add llmclozestat run <run_id>"
git push
```

## Current submission layout

The current runner writes:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

`run.jsonl` is the raw trial record file. `summary.json` is derived from it. `manifest.json` records package file hashes.

Raw results remain the source of truth.

## Reports

`reports/` should contain derived files only.

Examples:

```text
reports/run_index.csv
reports/blank_fills.csv
reports/fill_distribution.csv
reports/position_pass_rate.csv
```

Do not edit raw submission packages to make reports look better. Fix the generator or create a new run.

## Dataset compatibility

Datasets used for a run should be treated as pinned inputs.

Recommended options:

1. Keep the dataset path pointing to a specific release or commit of the base project.
2. Copy the dataset into `datasets/pinned/<dataset_id>/` before running.
3. Record the dataset hash from `environment.json` and do not rewrite old submissions.

During early development, dataset formats may still change. Once real comparisons begin, prefer versioned datasets and avoid modifying an existing dataset version in place.

## Not authentication

`model.toml` and `manifest.json` do not prove that the claimed model generated the outputs. They provide provenance metadata and package-level tamper detection.
