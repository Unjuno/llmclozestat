# Research Plan

This document outlines the research and data-collection plan for `llmclozestat`.

The project is not primarily a right/wrong benchmark. It is a local CLI workflow for recording what strings a model fills into each blank, then comparing blank-level fill distributions across models and conditions.

## 1. Core problem

Local model testing is often fragmented:

1. Users try models individually.
2. Outputs are not saved in a common format.
3. Prompt, dataset, parser, and generation conditions differ.
4. Single scores hide what the model actually tends to output.
5. Logs are hard to reuse or compare.

The core question is:

```text
How can repeated cloze completions be logged so that model-specific fill distributions, diversity, and systematic tendencies remain visible?
```

## 2. Method

`llmclozestat` uses multi-blank cloze items.

A model receives a problem with one or more blanks and outputs the completed full text. The parser extracts one fill per blank. Each blank keeps its own snapshot. Repeated runs accumulate fill distributions.

```text
multi-blank item
  -> completed model output
  -> extracted fill per blank
  -> blank-level snapshots
  -> repeated fill distributions
  -> model comparison
```

The primary observations are:

- `extracted_fill` for each blank;
- `fill_distribution` across repeated trials;
- repeated fill counts;
- `unique_fill_count`;
- `top_fill`;
- entropy or other diversity summaries;
- parse failures.

The secondary interpretation labels are:

- `accepted_fills`;
- `near_miss_fills`;
- `known_wrong_fills`;
- `content_pass`;
- `strict_pass_rate`.

These labels help interpret known expected or known problematic fills. They are not the main data.

## 3. Research questions

### RQ1: Structured logging

Can local cloze runs be stored as raw JSONL records that preserve one snapshot per blank?

### RQ2: Fill-distribution comparison

Can blank-level fill distributions reveal model differences hidden by a single score?

### RQ3: Diversity and concentration

Can models be compared by whether their fills concentrate on one completion or spread across many completions?

### RQ4: Conditioned model comparison

Can fill profiles be compared under fixed dataset, prompt, parser, and generation conditions?

## 4. Hypotheses

### H1: Model-specific fill distributions

Different models will produce different fill distributions on at least some shared blanks.

- PASS: At least one blank shows a stable difference in dominant fills, diversity, entropy, or repeated-fill patterns across models.
- FAIL: All tested models show nearly identical fill distributions across comparable blanks.
- UNCERTAIN: Too few trials, too few probes, or unstable generation settings make the distribution unreliable.

### H2: Language and wording effects

The same abstract probe can produce different fill distributions across language or wording variants.

- PASS: At least one variant changes dominant fills, diversity, or parse failures.
- FAIL: Comparable variants show no meaningful distribution difference.
- UNCERTAIN: Variant equivalence is too weak to support comparison.

### H3: Context effects

Fill distributions can change when the relevant context is local, sentence-level, cross-sentence, or long-context.

- PASS: At least one model shows distribution drift as context distance changes.
- FAIL: Context groups show no detectable distribution difference.
- UNCERTAIN: Context probes are too few or too heterogeneous.

## 5. Core entities

### Item

An item is one JSON object in `items.jsonl`. It contains `segments` and `blanks`.

Invariant:

```text
len(segments) == len(blanks) + 1
```

### Blank

A blank is the unit of extraction and distribution aggregation.

Each blank records:

- `blank_id`;
- `position`;
- `extracted_fill`;
- `fill_class`;
- parse status;
- content label when available.

### Run

A run is a set of trials under fixed conditions.

Each run records:

- model metadata;
- dataset metadata;
- prompt metadata;
- parser metadata;
- generation parameters;
- submitter and run identifiers.

## 6. Aggregation

Primary aggregates:

- `fill_distribution`;
- `unique_fill_count`;
- `top_fill`;
- entropy or diversity summaries;
- repeated-fill counts;
- `parse_fail_rate`.

Secondary aggregates:

- `content_pass_rate`;
- `instruction_following_pass_rate`;
- `item_format_pass_rate`;
- `strict_pass_rate`;
- `avg_latency_ms`.

Repeated fills are counted. They are not duplicates to remove.

## 7. Data collection workflow

```text
git clone
  -> run locally
  -> store raw JSONL under results/
  -> aggregate locally
  -> prepare submissions/<submitter_id>/<run_id>/
  -> write manifest.json for publishable submissions
  -> commit or open a pull request
```

Recommended publishable package:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

`manifest.json` supports package-level tamper detection. It does not prove model execution.

## 8. Analysis style

Weak claim:

```text
Model A is better.
```

Preferred claim:

```text
Under the same item, blank, prompt condition, parser condition, and generation condition, Model A concentrates on fill X, while Model B spreads fills across X, Y, and Z.
```

Recommended tables:

- model x probe;
- model x blank_id;
- model x language;
- model x context_distance;
- model x fill_distribution;
- model x unique_fill_count;
- model x top_fill;
- model x entropy;
- model x parse_fail_rate.

## 9. Expected contribution

The expected contribution is a reusable fill-distribution logging framework.

```text
multi-blank cloze probes + raw JSONL logs + blank-level fill distributions
```

This can make model-specific completion tendencies easier to inspect, reproduce, and compare.
