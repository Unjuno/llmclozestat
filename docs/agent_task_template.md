# Agent Task Template

Use this template when asking an automated coding agent to modify LLMCLOZESTAT.

The repository is a measurement tool. Treat implementation, prompts, parsers, datasets, schemas, and examples as parts of an experimental instrument, not as ordinary application content.

## Objective

State exactly one correction to make.

The task must be narrow. Do not combine unrelated fixes.

## Measurement intent

Before editing, state what the changed artifact is supposed to measure or protect.

Examples:

- spatial reasoning or spatial perspective handling;
- resistance to simple memorization;
- generalization under wording or language changes;
- degradation under quantization or backend changes;
- output-contract following;
- parser extractability;
- aggregate reproducibility;
- submission package integrity.

If the task touches a dataset item, probe, prompt, parser, or scoring rule, do not proceed until the measurement intent is explicit.

## Non-negotiable contracts

The following contracts must not be changed unless the task explicitly says so:

- Standard submission layout:
  - `environment.json`
  - `run.jsonl`
  - `summary.json`
  - `manifest.json`
- `summary.md` is not required standard output.
- `run-shards/` is not current runner output.
- `run.jsonl` is the primary per-trial data.
- `summary.json` is derived aggregate data.
- `manifest.json` is for package integrity.
- `environment.json` records execution conditions.
- Prompt wording changes are experimental condition changes.
- Prompt condition identity must not collide across materially different prompts.
- Parser/scoring changes must not silently redefine historical results.
- Problem items must declare what they test and what they do not test.

## Allowed changes

List the exact files or directories the agent may modify.

If the task does not require schema changes, do not modify schemas.

If the task does not require fixture regeneration, do not rewrite fixtures.

If the task does not require result-format changes, do not change result records.

## Forbidden changes

Do not:

- broaden the scope;
- refactor unrelated code;
- rename public fields casually;
- change standard package layout;
- reintroduce `summary.md` as required output;
- make optional artifacts required;
- change prompt wording without updating prompt identity;
- change parser behavior without tests;
- change aggregation semantics without documentation;
- update old fixtures just to make them look newer;
- add dataset items because they are merely grammatical or convenient;
- infer broad model capability from a narrow item.

## Files to inspect first

Before editing, inspect the files directly relevant to the task.

Always inspect tests before changing behavior.

For dataset or probe work, inspect:

- `docs/problem_data_policy.md`
- `schemas/item.schema.json`
- the target `datasets/<dataset_id>/items.jsonl`
- relevant validation tests

## Tests

Run the relevant focused tests first.

Then run the full test suite if available.

If tests cannot be run, report the exact reason.

## Acceptance criteria

The task is complete only if:

- implementation and documentation agree;
- tests cover the changed behavior;
- standard output layout is unchanged unless explicitly required;
- old experimental conditions remain distinguishable from new ones;
- problem items have explicit measurement intent and scoped claims;
- the final diff is narrow.

## Final report

Report:

- changed files;
- behavior changed;
- behavior intentionally not changed;
- measurement intent protected or clarified;
- tests run and results;
- unresolved risks;
- any mistakes made during the work.
