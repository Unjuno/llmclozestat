# Problem Data Policy

Problem data is the measurement instrument of this project. Do not add items only because they are grammatically valid. Every item must state what it is designed to test.

For item authoring, use `docs/problem_item_template.md` before adding or changing dataset items. That template forces each item to declare its measurement target, source grounding, anti-memorization controls, generalization scope, and expected error interpretation.

For measurement labels, use `docs/controlled_vocabulary.md` before introducing new `primary_skill` or broad `secondary_tags` values. The controlled vocabulary is currently recommended, not schema-required.

For domain-knowledge, technical-term, formula, standard, or structured-notation probes, also follow `docs/source_grounded_probes.md`. Citation is useful but not always required; provenance is required. The item must explain where the expected relation, term, formula, or structured output came from.

## Canonical item format

The canonical item format is JSONL.

```text
datasets/<dataset_id>/items.jsonl
```

Each line is one JSON object. YAML or Markdown authoring formats may be added later, but JSONL remains the normalized format read by the CLI.

## text_with_blanks and segments

`text_with_blanks` is for authoring, review, and display.

`segments` is the canonical parser input.

Prompt builders may render blank markers differently, for example as `（　　　）`, but scoring must rely on `segments` rather than the visual blank marker in `text_with_blanks`.

For `n` blanks:

```text
segments.length == blanks.length + 1
```

The reconstructed completed sentence is:

```text
segments[0] + fill_1 + segments[1] + fill_2 + ... + fill_n + segments[n]
```

## Required item intent

Every item must include `validation_target` with at least:

- `main_question`: what the item tests.
- `hypothesis`: the expected failure hypothesis.
- `success_condition`: what counts as successful behavior.
- `why_this_item_exists`: why this item belongs in the dataset.

Items without a clear validation target should be rejected.

The validation target must name a narrow capability or failure mode, not a broad label such as `reasoning`.

Good examples:

- spatial perspective handling;
- mirror body-correspondence handling;
- memorization-resistant paraphrase handling;
- wording generalization;
- translation equivalence;
- cross-sentence dependency;
- completed-text output-contract following;
- quantization or backend sensitivity;
- domain-term completion;
- structured-expression completion.

Bad examples:

- general intelligence;
- reasoning ability;
- language ability;
- common sense;
- model quality.

A broad research interest may motivate a dataset, but each item must still define a narrow measurement target.

## Required claim scope

Every new item must include `claim_scope`.

`claim_scope` defines what a successful result can and cannot support. This is required because the project is designed for scoped behavior claims, not broad global claims about a model.

Required shape:

```json
{
  "claim_scope": {
    "supports_claim": "short Japanese mirror body-correspondence handling under explicit wording",
    "does_not_support": [
      "general spatial reasoning",
      "long-context spatial reasoning",
      "observer-perspective transformation"
    ],
    "required_conditions": [
      "language=ja",
      "context_distance=sentence",
      "explicit body-correspondence wording"
    ],
    "generalization_limit": "This item supports only a local claim about this probe variant."
  }
}
```

Passing one item must not be interpreted as general ability.

## Source grounding and provenance

Domain and structured-output probes should not be created from an agent's unsupported guess.

Use source grounding when an item depends on:

- a domain-specific technical term;
- a formula or structured expression;
- a standard or specification;
- a published concept;
- a definition from a field handbook or textbook;
- a simple but explicit derivation.

A formal paper citation is valuable, especially for specialized probes, but the minimum requirement is provenance. The item must explain the origin of the accepted fill relation and any important wrong-fill interpretation.

Recommended optional shape:

```json
{
  "source_provenance": {
    "grounding_type": "paper | textbook | standard | official_docs | derivation | human_control",
    "sources": [
      {
        "title": "Source title",
        "identifier": "DOI, arXiv, ISBN, URL, spec number, or local note id",
        "locator": "section, theorem, equation, page, table, or paragraph",
        "role": "term_definition | formula | accepted_fill | wrong_fill | background"
      }
    ],
    "derivation_note": "Short explanation when the item is derived rather than directly quoted.",
    "copyright_note": "Use paraphrase or short excerpts only; do not embed large copyrighted passages."
  }
}
```

Source metadata is for item design, validation, and interpretation. Do not pass sources to the model during a standard run unless the run explicitly uses a separate source-assisted prompt condition.

## Identity fields

Problem identity is layered:

```text
probe_id    = abstract validation target
variant_id  = language-specific or wording-specific realization
item_id     = concrete JSONL item identifier inside a dataset
```

Rules:

- `probe_id` should remain stable across comparable language variants.
- `variant_id` should include the probe identity and language or wording variant.
- `item_id` must be unique inside a dataset.
- For multilingual variants, `item_id` should include or derive from `variant_id` unless there is a documented reason not to.

Recommended item ID pattern:

```text
<probe_id>.<language>.item_<serial>
```

Example:

```text
mirror_perspective_body_correspondence_0001.ja.item_001
mirror_perspective_body_correspondence_0001.en.item_001
```

The existing smoke item keeps its historical `item_id`, but new datasets should use the more explicit pattern.

## Responsibility separation

Do not mix every concern into the sentence itself. Problem authoring must separate these responsibilities:

| Responsibility | Stored in | Purpose |
|---|---|---|
| Validation intent | `validation_target` | Explain what the item tests and why it exists. |
| Claim scope | `claim_scope` | Explain what can and cannot be concluded from the item. |
| Source grounding | `source_provenance` or notes | Explain where the expected relation, term, formula, or structured output came from. |
| Measurement vocabulary | `primary_skill`, `secondary_tags` | Use controlled labels for aggregation and avoid broad claims. |
| Surface wording | `text_with_blanks` | Provide a human-readable item. |
| Parser structure | `segments` and `blanks` | Define how fills are extracted. |
| Scoring rule | `accepted_fills`, `near_miss_fills` | Define what counts as accepted or close. |
| Error interpretation | `expected_error_patterns`, `known_wrong_fills` | Explain what repeated wrong fills may mean. |
| Context dependency | `context_distance`, `depends_on`, `evidence_span` | Explain what information must be used. |
| Language variant | `language`, `probe_id`, `variant_id`, `translation_relation` | Separate the abstract probe from a language-specific wording. |

A good item should not test many unrelated things at once.

## Probe design workflow

Do not start from a random sentence. Start from a testable reason.

Recommended workflow:

```text
1. Decide the capability or failure mode to test.
2. Check `docs/controlled_vocabulary.md` for the closest existing `primary_skill`.
3. Record the source, derivation, or reviewed-control rationale.
4. Write the hypothesis.
5. Write the shortest item that isolates that hypothesis.
6. Define the claim scope.
7. Define accepted fills.
8. Define known wrong or near-miss fills.
9. Explain what each expected error means.
10. Check whether a wrong answer would be interpretable.
11. Decide whether the item needs language variants or paraphrase controls.
12. Only then add the item.
```

A good item should answer these questions:

- What does this item test?
- Why does this item belong in the dataset?
- What source, derivation, or reviewed control grounds the expected relation?
- What does the accepted fill demonstrate?
- What would a common wrong fill suggest?
- What can be concluded if the model passes?
- What must not be concluded from this item alone?
- Is the item testing one main thing, or several unrelated things?
- Can the fill be extracted mechanically from `segments`?
- Is the result language-dependent?
- If translated, is the translated item still testing the same thing?

## Measurement target examples

Use explicit tags. Prefer narrow names over broad names.

For canonical values and discouraged labels, see `docs/controlled_vocabulary.md`.

| Target family | Example `primary_skill` or tag | What it tests |
|---|---|---|
| Spatial reasoning | `mirror_body_correspondence` | Whether the model preserves spatial/body correspondence instead of using a surface inversion rule. |
| Memorization resistance | `anti_memorization_paraphrase` | Whether the model handles a paraphrased probe rather than recalling a familiar sentence. |
| Generalization | `wording_generalization` | Whether behavior survives wording changes under the same abstract probe. |
| Quantization sensitivity | `quantization_degradation_probe` | Whether a fill distribution shifts under a quantized model/backend. |
| Long-context use | `cross_sentence_dependency` | Whether a later blank depends on earlier context. |
| Instruction following | `completed_text_format_following` | Whether the model returns completed full text instead of labels or explanation. |
| Language transfer | `translation_equivalence_probe` | Whether language variants preserve the same validation target. |
| Domain vocabulary | `domain_term_completion` | Whether the model produces a precise field term rather than a vague substitute. |
| Structured notation | `structured_expression_completion` | Whether the model preserves a compact expression, formula, label, code fragment, or notation. |

Do not create a dataset whose items all say they test “reasoning” without narrower target tags.

## Generic substitutes in domain probes

Generic substitutes are distributional signals. They should not be silently accepted as correct technical terms.

Examples:

| Expected type | Generic substitute examples |
|---|---|
| Technical term | `概念`, `現象`, `性質`, `方法`, `仕組み` |
| Formula | `計算式`, `値`, `関係式` |
| Legal term | `権利`, `規則`, `制度` |
| Medical term | `病気`, `症状`, `治療` |
| Programming term | `処理`, `関数`, `データ` |

Generic substitutes may be useful as `known_wrong_fills` or later aggregate classes. They should become `near_miss_fills` only when the field context justifies the broader term.

## Anti-memorization and generalization controls

If an item is meant to test memorization resistance, it must document at least one control:

- paraphrase variants under the same `probe_id`;
- language variants with explicit `equivalence_level`;
- surface-wording variants that preserve the same validation target;
- known popular/canonical wording avoided in the item text;
- negative controls that are easy for memorization but not for the intended skill.

Do not claim memorization resistance merely because an item is synthetic.

If an item is meant to test generalization, define what changes and what stays fixed.

Examples:

- same `probe_id`, different `variant_id`;
- same accepted fill relation, different surface wording;
- same skill, different language;
- same context dependency, different entities;
- same prompt contract, different item text.

Do not aggregate variants as one generalization probe unless `claim_scope` explains why they are comparable.

## Multilingual probe design

Do not treat translation as automatic equivalence. A translated item can change difficulty, ambiguity, grammar, cultural assumptions, tokenization, or expected fills.

Recommended fields for language-aware items:

- `probe_id`: stable ID for the abstract probe.
- `variant_id`: stable ID for this language-specific variant.
- `language`: BCP-47-style language tag, such as `ja`, `en`, `fr`, `de`, `zh-Hans`.
- `source_variant_id`: variant this item was derived from, if any.
- `translation_relation`: `original`, `human_translation`, `adapted_translation`, or `non_equivalent_probe`.
- `translation_notes`: what changed during translation or adaptation.
- `equivalence_level`: `strict`, `near`, `adapted`, or `not_equivalent`.

### Equivalence levels

| Level | Meaning |
|---|---|
| `strict` | Same validation target, same relevant ambiguity, same expected reasoning. |
| `near` | Same main target, but wording or grammar changes difficulty slightly. |
| `adapted` | Same broad skill, but language-specific adaptation changes the exact probe. |
| `not_equivalent` | Similar topic, but should not be aggregated as the same probe. |

Repository-wide analysis should aggregate by `probe_id` only when language variants are marked `strict` or explicitly accepted as comparable.

Language-specific analysis should aggregate by `language` and `variant_id`.

## Required top-level fields

Items must include:

- `dataset_id`
- `probe_id`
- `variant_id`
- `item_id`
- `version`
- `language`
- `translation_relation`
- `equivalence_level`
- `item_type`
- `primary_skill`
- `secondary_tags`
- `validation_target`
- `claim_scope`
- `text_with_blanks`
- `segments`
- `blanks`
- `expected_full_texts`
- `ambiguity_level`
- `source_type`
- `review_status`

Recommended for source-grounded or domain-specific items:

- `source_provenance`

## Required blank fields

Each blank must include:

- `blank_id`
- `position`
- `primary_skill`
- `accepted_fills`
- `near_miss_fills`

Recommended fields:

- `known_wrong_fills`
- `expected_error_patterns`
- `context_distance`
- `depends_on`
- `evidence_span`

If `known_wrong_fills` is non-empty, `expected_error_patterns` should normally explain at least the important expected wrong fills.

## Fill lists

- `accepted_fills` must be non-empty.
- `near_miss_fills` contains close but not accepted fills.
- `known_wrong_fills` contains expected wrong fills useful for interpretation.
- Repeated strings inside a fill list should be rejected.
- Normalized duplicates should be detected by validation code, not only by schema.

## Multi-blank items

Multi-blank items are allowed. They are useful for testing long-distance context use, dependency between blanks, and positional failure patterns.

Each blank may define:

- `primary_skill`
- `context_distance`
- `depends_on`
- `evidence_span`
- `expected_error_patterns`

Recommended `context_distance` values:

- `local`
- `sentence`
- `cross_sentence`
- `long_context`

For dependent blanks, `depends_on` should name the earlier blank IDs whose results or surrounding context are needed.

## Fill classes

Early versions use these classes:

- `accepted`: the extracted fill is in `accepted_fills`.
- `near_miss`: the extracted fill is in `near_miss_fills`.
- `wrong`: the fill is extracted but not accepted or near-miss.
- `format_fail`: reserved for output-contract problems.
- `parse_fail`: the fill cannot be extracted.

Do not use LLM judging in v0.x. Prefer explicit accepted and near-miss lists.

## Repeated fills

Do not deduplicate repeated fills during scoring. Repeated identical wrong fills at the same blank are a signal of systematic model behavior.

Frequency-based statistics count all occurrences. Diversity statistics, such as `unique_fill_count`, count distinct fills separately.

## Example item

The smoke dataset contains the current reference example:

```text
datasets/smoke_v0/items.jsonl
```

New examples should follow the required-field list above and use explicit `claim_scope` and stable identity fields. Use `docs/problem_item_template.md` when drafting new items. Use `docs/source_grounded_probes.md` for domain-knowledge, technical-term, formula, standard, or structured-notation items.
