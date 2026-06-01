# Conceptual Model

This document defines the conceptual model for `llmclozestat`.

The project is a local-first CLI for collecting cloze-task measurement logs. It does not authenticate model outputs. It records enough structure to support re-aggregation, filtering, and comparison.

## Goal

The goal is not to produce a single score.

The goal is to collect structured evidence about model fill behavior:

- what strings a model fills into each blank;
- which fills repeat under fixed conditions;
- how concentrated or diverse the fill distribution is;
- where parse failures occur;
- how distributions change by language;
- how distributions change by probe type;
- how distributions change by prompt, parser, and generation condition;
- how results change across runs and submitters.

Pass/fail values are secondary labels for interpretation. The primary data is the extracted fill distribution.

## Main entities

### Probe

A `probe` is the abstract observation target.

It answers:

```text
What fill behavior are we trying to expose?
```

### Variant

A `variant` is a concrete language-specific or wording-specific realization of a probe.

Variants are not automatically equivalent. Each variant must declare:

- `language`;
- `translation_relation`;
- `equivalence_level`.

### Item

An `item` is one cloze problem stored as one JSON object in `items.jsonl`.

It contains:

- `validation_target`;
- `claim_scope`;
- `text_with_blanks`;
- `segments`;
- `blanks`;
- `expected_full_texts`.

### Blank

A `blank` is one missing span inside an item.

A multi-blank item creates one blank-level snapshot per blank. The number of blanks is item-dependent, but the processing rule is generic.

Invariant:

```text
len(segments) == len(blanks) + 1
len(blank_results) == len(blanks)
```

### Fill

A `fill` is the extracted text produced by the model for a blank.

Repeated fills are counted. They are not deduplicated.

### Trial

A `trial` is one model response for one item under one condition.

One trial creates one JSONL result record.

### Run

A `run` is a collection of trials produced with a shared environment and condition.

A run should have:

- `submitter_id`;
- `run_id`;
- dataset information;
- model information;
- backend information;
- generation parameters;
- prompt metadata;
- parser metadata.

Required prompt and parser metadata include:

- `prompt_template_id`;
- `prompt_language`;
- `support_mode`;
- `f_shot`;
- `blank_rendering`;
- `extraction_mode`;
- `generation_config` or `generation_config_hash`.

### Submission

A `submission` is a shareable package prepared for Git commit or pull request.

Recommended publishable layout:

```text
submissions/<submitter_id>/<run_id>/
  environment.json
  run.jsonl
  summary.json
  manifest.json
```

Submissions are self-reported. They are not authenticated model certificates.

`manifest.json` supports package-level tamper detection only. It does not prove that the claimed model generated the outputs.

## Data path

```text
probe design
  -> language-specific variant
  -> item JSONL
  -> prompt
  -> model output
  -> parser/scorer
  -> blank-level snapshots
  -> raw result JSONL
  -> aggregate fill distributions
  -> optional publishable submission package
  -> manifest.json for package-level tamper detection
```

## Observation model

The central value is the extracted fill:

```text
z_{m,r,i,b,t}
```

This is the string filled by model `m` during run `r`, for item `i`, blank `b`, trial `t`.

The empirical fill distribution is:

```text
P_m(z | i,b) = n_{m,i,b,z} / N_{m,i,b}
```

where `n_{m,i,b,z}` is the count of a specific fill string and `N_{m,i,b}` is the number of trials for that model/item/blank condition.

## Secondary scoring labels

The system also records pass/fail-style labels, but they are not the main output.

### Blank-level values

Each blank records:

- `extracted_fill`;
- `blank_parse_pass`;
- `content_pass`;
- `parse_fail`;
- `fill_class`.

`content_pass` and `fill_class` help interpret known anchors. They should not replace analysis of the full fill distribution.

Recommended fill classes:

- `accepted`;
- `near_miss`;
- `known_wrong`;
- `wrong`;
- `parse_fail`.

### Item-level values

Each item records:

- `instruction_following_pass`;
- `item_format_pass`;
- `item_partial_score`;
- `item_strict_pass`.

These values are useful for filtering and debugging. They are not the project's primary research signal.

### Run-level values

A run aggregates item and blank results into:

- fill distributions;
- unique fill counts;
- top fills;
- entropy and diversity statistics;
- repeated-fill counts;
- parse-fail rates;
- secondary pass rates;
- latency statistics.

## Variable table

| Symbol | Meaning | Unit | Definition | Domain / Assumption | Type |
|---|---|---:|---|---|---|
| `m` | model | none | evaluated model identifier | finite set of model IDs | categorical |
| `u` | submitter | none | submitter identifier | stable local or GitHub name | categorical |
| `r` | run | none | run identifier | unique within submitter | categorical |
| `i` | item | none | cloze item identifier | item in dataset | categorical |
| `b` | blank | none | blank identifier inside item | blank in item | categorical |
| `t` | trial | count | repeated trial index | positive integer | integer |
| `z_{m,r,i,b,t}` | extracted fill | none | fill extracted from model output | string or null | categorical/string |
| `n_{m,i,b,z}` | fill count | count | number of times fill `z` appears for model/item/blank | non-negative integer | integer |
| `N_{m,i,b}` | trial count | count | number of trials for model/item/blank | positive integer | integer |
| `P_m(z | i,b)` | fill probability estimate | ratio | `n_{m,i,b,z} / N_{m,i,b}` | `[0,1]` | scalar |
| `A_{i,b}` | accepted fill set | none | optional anchor set of accepted fills for item `i`, blank `b` | finite set | set |
| `Y_{m,r,i,b,t}` | blank content-pass label | none | 1 if extracted fill is in `A_{i,b}`, else 0 | `{0,1}` | Bernoulli |
| `F_{m,r,i,t}` | item format-pass label | none | 1 if whole output follows completed-text format | `{0,1}` | Bernoulli |
| `G_{m,r,i,t}` | instruction-following label | none | 1 if explicit output contract was followed | `{0,1}` | Bernoulli |
| `B_i` | blank set | count | blanks belonging to item `i` | non-empty finite set | set |
| `S_{m,r,i,t}` | item partial-score label | ratio | accepted blank count divided by blank count | `[0,1]` | scalar |
| `Q_{m,r,i,t}` | item strict-pass label | none | 1 if all blanks pass and item instruction/format passes | `{0,1}` | Bernoulli |

## Basic equations

### Fill count

```text
n_{m,i,b,z} = count of trials where z_{m,r,i,b,t} = z
```

### Empirical fill distribution

```text
P_m(z | i,b) = n_{m,i,b,z} / N_{m,i,b}
```

Repeated identical fills increase `n_{m,i,b,z}`. They are not removed.

### Optional content-pass label

```text
Y_{m,r,i,b,t} = 1 if z_{m,r,i,b,t} is in A_{i,b}, otherwise 0
```

### Optional item partial score

```text
S_{m,r,i,t} = (1 / |B_i|) * sum over b in B_i of Y_{m,r,i,b,t}
```

### Optional item strict-pass label

```text
Q_{m,r,i,t} = G_{m,r,i,t} * F_{m,r,i,t} * product over b in B_i of Y_{m,r,i,b,t}
```

## Unit check

- `n_{m,i,b,z}` is a count.
- `N_{m,i,b}` is a count.
- `n / N` is a ratio.
- `Y`, `F`, `G`, and `Q` are 0/1 labels.
- `S` is a ratio from 0 to 1.

The primary distribution values are dimensionless and suitable for aggregation.

## Interpretation rules

### Distribution concentration

A repeated pattern is stronger than a single output.

Example:

```text
fill_a: 90%
fill_b: 10%
```

This suggests the model concentrates on `fill_a` under the given condition.

### Distribution diversity

```text
fill_a: 30%
fill_b: 25%
fill_c: 20%
other: 25%
```

This suggests the model spreads mass across several completions. Whether that is useful or problematic depends on the task condition.

### Known anchors

If a fill is in `known_wrong_fills`, repeated mass on that fill is interpretable. If a fill is not listed, do not discard it. It may reveal a model-specific tendency that was not anticipated by the item author.

### Language-specific effect

If a model's distribution changes across language variants, do not immediately infer a general reasoning failure. Check:

- variant equivalence;
- wording differences;
- accepted-fill anchors;
- grammar constraints;
- tokenization or script effects.

### Prompt or parser effect

If behavior changes across `prompt_template_id`, `prompt_language`, `support_mode`, `blank_rendering`, or `extraction_mode`, do not report it as a pure model capability difference.

Group or stratify by those fields before drawing model comparisons.

### Submitter/run filtering

Because submissions are self-reported, aggregation must preserve `submitter_id` and `run_id` so later reports can exclude suspicious or broken runs without editing raw logs.

## Research use

A defensible claim is not:

```text
This tool proves model X is better.
```

A better claim is:

```text
This tool collects structured cloze-task logs and estimates model-specific fill distributions, repeated fill patterns, format-following behavior, language-variant effects, and prompt/parser-condition effects under documented conditions.
```

That claim is measurable and falsifiable.
