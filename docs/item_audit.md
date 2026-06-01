# Item Audit Log

This document records observations about existing dataset items.

The goal is not to rewrite items immediately. The goal is to observe whether each dataset item is a usable measurement instrument under the current problem-data contract.

## Audit scope

Observed datasets:

- `datasets/seed_probes_v0/items.jsonl`
- `datasets/template_probes_v0/items.jsonl`

Related checks observed:

- `tests/test_seed_probes_dataset.py`
- `tests/test_template_probes_dataset.py`
- `tests/test_dataset_item_consistency.py`

## Core interpretation rule

A dataset must be interpretable from its own fixed contents and recorded run conditions.

Do not make a dataset depend on another dataset, another model repository, or an unrecorded external comparison in order to explain what it measures.

A run may later be compared across models, quantizations, or backends, but each submitted result must still be valid as a record of:

- one dataset hash;
- one prompt condition;
- one parser config;
- one generation config;
- one model identity;
- one model repository identity where applicable.

This is especially important for the one-model-one-repository policy. Quantized variants should be treated as distinct model identities or distinct model repositories according to the repository policy, not as hidden variants inside one mixed result stream.

## What cloze probes can observe

Cloze probes are useful because they capture fill distributions, not only correctness.

The important signal is often not just whether an accepted fill appears, but what appears instead.

Examples of observable signals:

| Observation | Possible interpretation |
|---|---|
| Accepted technical term appears consistently | The model can produce the expected domain term under this wording and condition. |
| Vague substitute appears instead of a required technical term | The model may be weak on that domain vocabulary or lacks stable access to that concept under this prompt. |
| Common wrong technical term appears repeatedly | The model may have a systematic concept confusion. |
| Generic word replaces a precise field term | The model may rely on surface plausibility rather than domain-specific representation. |
| Output format is structurally wrong | The model may fail the output contract independently of domain knowledge. |
| Quantized variant shifts toward generic or wrong fills | The quantization/backend condition may degrade domain-specific completion stability. |
| Paraphrase variant changes the fill distribution sharply | The model may be sensitive to surface wording rather than the abstract probe. |

Do not overclaim from one item. Treat each item as a controlled observation point.

## Current state summary

| Dataset | Role | Current judgment |
|---|---|---|
| `seed_probes_v0` | Historical single-blank seed dataset | Useful as legacy smoke/seed coverage, not as the future diagnostic shape. |
| `template_probes_v0` | Multi-blank diagnostic item template dataset | Better aligned with the intended future item shape. |

## Positive observations

### 1. Datasets already avoid benchmark overclaiming

`seed_probes_v0/README.md` explicitly says the dataset is not a benchmark and must not be used for leaderboard-style claims.

`template_probes_v0/README.md` also says it is a template library for item shape, parser compatibility, and aggregation behavior, not proof of broad mathematical, physical, programming, or logical reasoning ability.

This is correct. The repository is moving toward a measurement-instrument model instead of a leaderboard benchmark model.

### 2. Existing items already carry measurement metadata

Observed items include:

- `validation_target.main_question`
- `validation_target.hypothesis`
- `validation_target.success_condition`
- `validation_target.why_this_item_exists`
- `claim_scope.supports_claim`
- `claim_scope.does_not_support`
- `claim_scope.required_conditions`
- `claim_scope.generalization_limit`

This matches the current item schema direction.

### 3. Current tests already protect important static consistency

`tests/test_dataset_item_consistency.py` checks that:

- `text_with_blanks` matches `segments` plus blank markers;
- `expected_full_texts` can be generated from accepted fills;
- `known_wrong_fills` do not generate expected full texts;
- `expected_error_patterns[*].fill` is listed in `known_wrong_fills`.

These checks are valuable because they protect the parser/scoring boundary from silent item drift.

### 4. `template_probes_v0` is closer to the target diagnostic shape

`template_probes_v0` demonstrates that one item can observe several related blanks under one measurement target.

The quantity comparison item observes both the numeric difference and final label.

The formula item observes both the target concept and formula expression.

This is better than a single blank when the failure mode has internal structure.

## Weaknesses observed

### W1. `seed_probes_v0` is intentionally legacy, but still easy to overread

`seed_probes_v0` contains single-blank items for:

- `causal_direction`
- `spatial_perspective`
- `temporal_order`
- `quantity_comparison`

The README correctly labels this as historical seed data, but downstream users or agents may still treat it as a benchmark if they only see the item file.

Risk:

- single-blank success can be overinterpreted as broad skill;
- single-blank failure can be overinterpreted as lack of broad skill;
- repeated runs are needed before any useful distributional claim.

Recommended action:

- Keep `seed_probes_v0` as legacy seed/smoke only.
- Do not expand it as the main diagnostic dataset.
- If it is expanded, require an explicit exception reason for each new single-blank item.

### W2. Some `success_condition` fields could be clearer

Example pattern:

```text
success_condition: 断定を補完する。
```

For the causal item, this is technically compatible with the completed sentence `断定できない`, but the wording can be misread as endorsing overconfident causal assertion.

Recommended action:

- Prefer wording such as: `accepted fill is 断定, producing a completed sentence that denies causal certainty.`
- Avoid success-condition phrasing that can be read without the full sentence context.

### W3. Anti-memorization controls are not yet present as item families

Current items are human-designed and narrow, but the datasets do not yet include explicit paraphrase/control families for memorization resistance.

Risk:

- a model may solve an item from phrase familiarity or local collocation rather than the intended capability;
- synthetic origin alone does not prove memorization resistance.

Recommended action:

- Add future variant families under stable `probe_id` values:
  - canonical wording;
  - paraphrased wording;
  - entity-swapped wording;
  - adversarial near wording;
  - language variant where appropriate.

### W4. Controlled vocabulary is still informal

Current `primary_skill` values are reasonably narrow:

- `causal_direction`
- `spatial_perspective`
- `temporal_order`
- `quantity_comparison`
- `formula_representation`

But `secondary_tags` include broad tags such as:

- `logic`
- `causality`
- `math`
- `area`

These are not necessarily wrong as secondary tags, but uncontrolled tag growth will damage aggregation.

Recommended action:

- Add a lightweight controlled vocabulary document before adding many more items.
- Separate:
  - `primary_skill`: narrow measurement target;
  - `secondary_tags`: descriptive but preferably drawn from a known list;
  - `dataset_family`: optional future concept for broader grouping.

### W5. Multi-blank dependencies are present, but not yet deeply validated

`template_probes_v0` uses `depends_on` for later blanks.

Current static tests check structure and accepted/wrong fill consistency, but they do not yet check semantic consistency between dependent blanks beyond expected full-text reachability.

Recommended action:

- Keep dependency checks simple for now.
- Later, add narrow tests that verify dependent blanks name valid earlier blank IDs.
- Do not introduce LLM judging for dependency correctness.

### W6. Formula item exposes notation-normalization pressure

The formula item accepts variants such as:

- `w*h`
- `h*w`
- `w×h`
- `h×w`

This is useful, but it also shows that structured expression items will quickly need notation-specific normalization policies.

Risk:

- accepted fill lists grow without bound;
- near-miss vs accepted becomes inconsistent;
- parser and scoring become ad hoc.

Recommended action:

- Keep formula items small until notation normalization is explicitly designed.
- Do not broaden formula claims beyond the local item.
- Consider a future `structured_expression_policy.md` if more formula/code/regex items are added.

### W7. Domain-vocabulary weakness can be observed, but must be scoped

A useful future probe family is domain-term completion.

Example target:

- the sentence requires a precise technical term;
- accepted fills include that term and known equivalent forms;
- known wrong fills include vague substitutes and common confusions;
- repeated generic substitutes are treated as a distributional weakness signal.

Risk:

- domain-term probes can become memorization probes if they use canonical textbook wording;
- field-specific terms can have multiple valid synonyms;
- absence of an expected term is not direct proof that the model never learned the concept.

Recommended action:

- For domain probes, require `claim_scope` to state the field, wording, and accepted synonym policy.
- Use paraphrase variants to separate surface memorization from concept availability.
- Record generic substitutes as known wrong or near-miss only when interpretation is justified.

### W8. Structured output-format probes are valid, but should be separated from domain-knowledge probes

Cloze probes can test output structure, such as formulas, labels, typed values, or compact notation.

However, output-structure failure and domain-knowledge failure are different failure modes.

Recommended action:

- If the item tests structured output format, set `primary_skill` accordingly, for example `structured_expression_completion` or `completed_text_format_following`.
- If the item tests domain knowledge, keep output structure simple unless structure is part of the target.
- Do not mix format difficulty and domain difficulty unless the item explicitly declares both and remains interpretable.

## Dataset-by-dataset notes

### `seed_probes_v0`

Current role:

- historical seed dataset;
- smoke/sanity checks;
- single-blank item examples;
- not the diagnostic target shape.

Observed strengths:

- clear claim boundaries;
- reviewed items;
- known wrong fills present;
- expected error patterns present;
- each item has a narrow local target.

Observed risks:

- single-blank structure is weak for diagnostic interpretation;
- broad secondary tags can invite overclaiming;
- anti-memorization controls are not represented as variant families.

Decision:

- Keep as legacy seed.
- Do not expand except for explicitly justified smoke/control cases.

### `template_probes_v0`

Current role:

- intended item shape examples;
- multi-blank diagnostic templates;
- parser/aggregation compatibility examples.

Observed strengths:

- multi-blank structure reveals internal failure patterns;
- `depends_on` is used where later blanks depend on earlier context;
- item README explains the interpretation boundary.

Observed risks:

- formula/structured-expression items may pressure the parser before notation policy is ready;
- current dependency validation is mostly structural, not semantic;
- only two examples exist, so the dataset is a template seed, not broad coverage.

Decision:

- Continue using as the preferred shape for future diagnostic probes.
- Add new families only with explicit measurement target and variant strategy.

## Recommended next actions

1. Add a controlled vocabulary document for `primary_skill` and common `secondary_tags`.
2. Add static validation for `depends_on` references, ensuring they point to existing earlier blanks.
3. Improve ambiguous `success_condition` wording in existing items without changing accepted fills.
4. Design a small domain-vocabulary probe family where generic substitutes are interpretable distributional signals.
5. Design paraphrase variants for at least one existing probe to observe memorization resistance.
6. Keep quantized model results separate by model identity/repository policy; do not mix quantization variants into one result stream.

## Current audit conclusion

The existing datasets are usable as seed/template material, not as broad benchmarks.

The next improvement should not be more items immediately. The next improvement should be a small controlled vocabulary plus stronger static checks for item structure and dependency references.
