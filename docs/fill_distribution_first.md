# Fill Distribution First

`llmclozestat` is not primarily a right/wrong benchmark.

The primary data is the distribution of strings that a model fills into each blank under fixed conditions.

## Core idea

```text
multi-blank cloze item
  -> model completes the full text
  -> parser extracts one fill per blank
  -> each blank keeps its own snapshot
  -> repeated runs build fill distributions
  -> models are compared by distribution shape, diversity, and systematic tendencies
```

## Primary observations

The main observations are:

- `extracted_fill` for each blank;
- `fill_distribution` for each blank across repeated trials;
- repeated fills, including repeated unexpected fills;
- `unique_fill_count`;
- `top_fill`;
- entropy or other diversity summaries;
- parse failures, because they show where the output could not be structurally recovered.

## Secondary labels

`accepted_fills`, `near_miss_fills`, `known_wrong_fills`, `content_pass`, and `strict_pass_rate` are secondary interpretation aids.

They are useful for anchoring known expected or known problematic fills, but they are not the central purpose of the project.

A model that does not produce the expected fill may still reveal useful behavior through its distribution of alternative fills.

## What should not happen

Do not reduce the project to:

```text
problem -> correct/incorrect -> score
```

That loses the main signal.

The project should preserve:

```text
problem -> repeated fill strings -> blank-level distributions -> model comparison
```

## Model comparison

A useful comparison should say things like:

```text
Under the same item, prompt condition, parser condition, and generation settings,
Model A concentrates on one fill while Model B spreads probability mass over several related fills.
```

or:

```text
At blank_2, Model A repeatedly emits a domain-specific alternative fill,
while Model B emits generic filler words or parse failures.
```

These claims are more faithful to the project than broad statements such as:

```text
Model A is better.
```

## Item design implication

Diagnostic items should usually have multiple blanks.

The goal is not just to ask for one answer. The goal is to expose how the model completes several related slots in a shared context, and to record where the distribution concentrates, spreads, or drifts.
