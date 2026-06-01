# Controlled Vocabulary

This document defines the current recommended vocabulary for dataset item measurement labels.

The vocabulary is intentionally lightweight. It is a documentation contract first, not a schema lock. Add validation only after the vocabulary has stabilized against real datasets.

## Purpose

LLMCLOZESTAT aggregates fill distributions. If equivalent concepts use many different labels, later analysis becomes noisy.

Bad drift examples:

```text
spatial_reasoning
spatial
space_reasoning
mirror_reasoning
mirror_spatial
perspective
```

Use narrow `primary_skill` values for the main measurement target, and use `secondary_tags` only to add descriptive context.

## Field roles

| Field | Role | Rule |
|---|---|---|
| `primary_skill` | One narrow main target for the item or blank. | Prefer one of the canonical values below. |
| `secondary_tags` | Descriptive modifiers. | Use sparingly; do not inflate claims. |
| `item_type` | Structural item shape. | Describes format, not broad capability. |
| `probe_id` | Abstract probe identity. | Stable across comparable variants. |
| `variant_id` | Wording/language/source variant. | Changes when wording, language, or source condition changes. |

A single item should not use `primary_skill` to claim a broad ability such as `reasoning`, `intelligence`, or `math`.

## Canonical `primary_skill` values

| Value | Use for | Do not use for |
|---|---|---|
| `causal_direction` | Local cause/effect direction and avoiding reverse inference from effect to cause. | General causal reasoning. |
| `spatial_perspective` | Left/right or viewpoint transformations under explicit wording. | All spatial reasoning. |
| `mirror_body_correspondence` | Mirror/body side correspondence probes. | All mirror reasoning or visual reasoning. |
| `temporal_order` | Explicit event ordering in short context. | General planning or timeline reasoning. |
| `quantity_comparison` | Small numeric comparison and label binding. | General mathematics. |
| `formula_representation` | Completing a known formula or compact mathematical expression under defined variables. | General symbolic math. |
| `domain_term_completion` | Producing a precise field term instead of a vague or neighboring term. | General domain expertise. |
| `structured_expression_completion` | Producing compact notation such as formula, regex, code fragment, label, unit, or symbolic form. | Free-form explanation. |
| `wording_generalization` | Same abstract probe under changed surface wording. | Broad generalization. |
| `translation_equivalence_probe` | Same or near-same probe across languages with documented equivalence. | General multilingual ability. |
| `anti_memorization_paraphrase` | Paraphrase/control variants that reduce phrase memorization. | Proof of no memorization. |
| `memorized_continuation_detection` | Canonical snippet continuation, source-like extra output, or contamination-signal behavior. | Definitive proof of training-data membership. |
| `completed_text_format_following` | Whether the model obeys completed-full-text-only output contract. | Domain knowledge. |
| `cross_sentence_dependency` | A blank depends on previous sentence context. | Long-context ability in general. |
| `quantization_degradation_probe` | A probe family intended for comparing fill distributions across quantization/backend variants under separated model identities. | A standalone item result. |

## Recommended `secondary_tags`

Use tags to clarify the local mechanism, not to expand the claim.

### Spatial and perspective tags

```text
left_right
viewpoint_control
mirror_relation
body_side
anti_surface_left_right_rule
```

### Causality and order tags

```text
causality
reverse_inference
event_order
recency_bias
```

### Numeric and symbolic tags

```text
numeric_comparison
label_binding
small_integer
formula_blank
unit_dimension
structured_notation
```

### Domain and source tags

```text
domain_vocabulary
technical_term
generic_substitute
source_grounded
canonical_snippet
contamination_signal
unprompted_continuation
```

### Generalization and robustness tags

```text
paraphrase_variant
canonical_wording
edited_variant
translation_variant
quantization_sensitive
backend_sensitive
```

### Output and parser tags

```text
completed_text_only
format_control
parse_sensitive
multi_blank
single_blank_control
```

## Deprecated or discouraged labels

Do not use these as `primary_skill` values:

| Discouraged value | Reason | Prefer |
|---|---|---|
| `reasoning` | Too broad. | A narrow target such as `temporal_order`, `causal_direction`, or `quantity_comparison`. |
| `intelligence` | Not measurable by one cloze item. | A narrow observable behavior. |
| `math` | Too broad. | `quantity_comparison`, `formula_representation`, or `structured_expression_completion`. |
| `logic` | Too broad unless scoped. | `causal_direction`, `temporal_order`, or a future narrow logical-form skill. |
| `knowledge` | Too broad. | `domain_term_completion` or a field-specific future skill. |
| `language_ability` | Too broad. | `translation_equivalence_probe`, `wording_generalization`, or `completed_text_format_following`. |
| `common_sense` | Ambiguous. | Define the specific relation being tested. |
| `model_quality` | Not an item-level capability. | Use aggregate metrics outside item metadata. |

Broad words may appear as `secondary_tags` only when they are descriptive and not used for claims.

## Adding a new primary skill

Add a new `primary_skill` only when all conditions hold:

1. Existing values do not fit.
2. The new value names one observable behavior or failure mode.
3. The value can be tested by cloze completion under fixed prompt conditions.
4. The value has a clear `does_not_support` boundary.
5. At least one dataset item or planned item family will use it.
6. The new value is documented here before broad use.

Do not add synonyms for existing values.

## Relation to validation

Current status:

```text
controlled vocabulary is recommended, not schema-required
```

Future static checks may warn when:

- `primary_skill` is not in this document;
- `secondary_tags` contain discouraged broad labels;
- `primary_skill` is too broad;
- `depends_on` points to an unknown or later blank;
- a source-grounded item lacks `source_provenance` or equivalent notes.

Warnings should come before hard failures. The repository still contains legacy seed items and early design examples.

## Current dataset mapping

Observed current datasets use these values:

| Dataset | Current values |
|---|---|
| `seed_probes_v0` | `causal_direction`, `spatial_perspective`, `temporal_order`, `quantity_comparison` |
| `template_probes_v0` | `quantity_comparison`, `formula_representation` |

These values are acceptable. `seed_probes_v0` remains a legacy seed dataset, not a benchmark.
