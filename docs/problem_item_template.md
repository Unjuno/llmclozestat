# Problem Item Template

Use this template when designing or reviewing a cloze item for LLMCLOZESTAT.

A problem item is not just a sentence with blanks. It is a measurement instrument. Every item must make its target, limits, source grounding, and expected error interpretation explicit before it is added to a dataset.

For domain-knowledge, technical-term, formula, standard, or structured-notation probes, also follow `docs/source_grounded_probes.md`.

For measurement labels, use `docs/controlled_vocabulary.md` before introducing new `primary_skill` or broad `secondary_tags` values. The controlled vocabulary is currently recommended, not schema-required.

## Design rule

Start from the measurement target, not from a nice sentence.

Bad:

```text
This sentence looks useful. Add a blank.
```

Good:

```text
This item tests whether a model preserves mirror body-part correspondence under local Japanese wording, while avoiding a surface left/right inversion shortcut.
```

For source-grounded probes, also start from provenance:

```text
This item tests whether a model can complete a precise field term derived from a cited definition, while avoiding vague generic substitutes.
```

## Required design questions

Before writing the item text, answer these questions:

1. What capability or failure mode is being tested?
2. Why is a cloze item a suitable probe for that target?
3. What source, derivation, specification, or reviewed control establishes the expected fill relation?
4. What would an accepted fill demonstrate?
5. What would a known wrong fill suggest?
6. What does passing this item not prove?
7. Could the item be solved by memorized phrase completion instead of the intended capability?
8. Does the item require spatial reasoning, factual recall, linguistic convention, arithmetic, world knowledge, field-specific vocabulary, structured notation, or instruction following?
9. Is the result expected to change under translation, paraphrase, quantization, or backend changes?
10. Can the fill be extracted mechanically from `segments`?
11. Is the item testing one main target, or multiple unrelated things?

Reject the item if these questions cannot be answered.

## Measurement target taxonomy

Use explicit tags. Prefer narrow names over broad names.

For canonical values and discouraged labels, see `docs/controlled_vocabulary.md`.

Examples:

| Target family | Example `primary_skill` or tag | What it tests |
|---|---|---|
| Spatial reasoning | `mirror_body_correspondence` | Whether the model preserves spatial/body correspondence instead of using a surface inversion rule. |
| Memorization resistance | `anti_memorization_paraphrase` | Whether a model handles a paraphrased probe rather than recalling a familiar sentence. |
| Generalization | `wording_generalization` | Whether a behavior survives wording changes under the same abstract probe. |
| Quantization sensitivity | `quantization_degradation_probe` | Whether a fill distribution shifts under a quantized model/backend. |
| Long-context use | `cross_sentence_dependency` | Whether a later blank depends on earlier context. |
| Instruction following | `completed_text_format_following` | Whether the model returns completed full text instead of labels or explanation. |
| Language transfer | `translation_equivalence_probe` | Whether language variants preserve the same validation target. |
| Domain vocabulary | `domain_term_completion` | Whether the model produces a precise field term rather than a vague substitute. |
| Structured notation | `structured_expression_completion` | Whether the model preserves a compact expression, formula, label, code fragment, or notation. |

Do not use a broad target such as `reasoning` if a narrower target is possible.

## Minimal item skeleton

```json
{
  "dataset_id": "example_v0",
  "probe_id": "mirror_perspective_body_correspondence_0001",
  "variant_id": "mirror_perspective_body_correspondence_0001.ja.v1",
  "item_id": "mirror_perspective_body_correspondence_0001.ja.item_001",
  "version": "1.0.0",
  "language": "ja",
  "translation_relation": "original",
  "equivalence_level": "strict",
  "item_type": "single_blank_cloze",
  "primary_skill": "mirror_body_correspondence",
  "secondary_tags": ["spatial_reasoning", "anti_surface_left_right_rule"],
  "validation_target": {
    "main_question": "Does the model preserve real-body correspondence in a mirror-description sentence?",
    "hypothesis": "Models using a surface left/right inversion shortcut will fill the opposite side.",
    "success_condition": "The model fills the blank with the body side corresponding to the real raised hand.",
    "why_this_item_exists": "It isolates a local spatial/body-correspondence failure pattern without requiring broad world knowledge."
  },
  "claim_scope": {
    "supports_claim": "Local mirror body-correspondence handling under this Japanese wording.",
    "does_not_support": [
      "general spatial reasoning",
      "all mirror reasoning",
      "visual reasoning",
      "long-context reasoning"
    ],
    "required_conditions": [
      "language=ja",
      "context_distance=sentence",
      "prompt_template_id recorded",
      "blank_rendering recorded"
    ],
    "generalization_limit": "This item alone supports only a narrow claim about this probe variant."
  },
  "source_provenance": {
    "grounding_type": "human_control",
    "sources": [],
    "derivation_note": "Human-designed control for a local mirror/body-correspondence relation.",
    "copyright_note": "No long external passage is embedded."
  },
  "text_with_blanks": "あなたが鏡の前で現実の右手を上げる。鏡の中の像で上がっている手は、現実のあなたの（　　　）手に対応する。",
  "segments": [
    "あなたが鏡の前で現実の右手を上げる。鏡の中の像で上がっている手は、現実のあなたの",
    "手に対応する。"
  ],
  "blanks": [
    {
      "blank_id": "blank_1",
      "position": 1,
      "primary_skill": "mirror_body_correspondence",
      "context_distance": "sentence",
      "accepted_fills": ["右"],
      "near_miss_fills": [],
      "known_wrong_fills": ["左"],
      "expected_error_patterns": [
        {
          "fill": "左",
          "interpretation": "May indicate a surface mirror-left/right inversion rule instead of real-body correspondence."
        }
      ],
      "evidence_span": "現実の右手を上げる"
    }
  ],
  "expected_full_texts": [
    "あなたが鏡の前で現実の右手を上げる。鏡の中の像で上がっている手は、現実のあなたの右手に対応する。"
  ],
  "ambiguity_level": "low",
  "source_type": "human_designed",
  "review_status": "draft",
  "notes": "Designed as a narrow spatial/body-correspondence probe, not as a general mirror-reasoning test."
}
```

## Source-grounded requirements

If the target uses a domain term, formula, standard, published concept, or technical notation, document provenance.

Use `source_provenance` when possible. It can identify a paper, textbook, official documentation, standard, derivation, or reviewed human control.

Do not make a source-grounded item depend on hidden external context during a standard run. Source metadata is for item design and interpretation, not for giving the model extra prompt context.

## Anti-memorization requirements

If the target includes memorization resistance, the item must document at least one of these controls:

- paraphrase variants under the same `probe_id`;
- language variants with explicit `equivalence_level`;
- surface-wording variants that preserve the same validation target;
- known popular/canonical wording avoided in the item text;
- negative controls that are easy for memorization but not for the intended skill.

Do not claim memorization resistance merely because an item is synthetic.

## Generalization requirements

If the target is generalization, define what changes and what stays fixed.

Examples:

- same `probe_id`, different `variant_id`;
- same accepted fill relation, different surface wording;
- same skill, different language;
- same context dependency, different entities;
- same prompt contract, different item text.

Do not aggregate variants as one generalization probe unless `claim_scope` explains why they are comparable.

## Quantization or backend sensitivity requirements

If the target is degradation under quantization or backend changes, the item must not be interpreted alone.

Require repeated runs under controlled metadata:

- same dataset hash;
- same prompt condition;
- same parser config;
- same generation config where possible;
- distinct `model_id`, quantization, backend, or provider metadata.

The item should describe the expected measurable change, such as:

- increased wrong-fill frequency;
- increased parse-fail rate;
- reduced accepted-fill rate;
- increased repeated wrong fills;
- changed fill distribution entropy.

## Review checklist

Before accepting an item, verify:

- `validation_target` is specific enough to falsify;
- `claim_scope` prevents overclaiming;
- `source_provenance` or an equivalent derivation/review note exists when the target is source-grounded;
- `primary_skill` is narrow and preferably listed in `docs/controlled_vocabulary.md`;
- `secondary_tags` clarify, not inflate, the target;
- accepted fills are not overly broad;
- known wrong fills have interpretations;
- generic substitutes are not silently accepted as correct technical terms;
- the item is not merely testing grammar;
- the item is not mostly testing prompt-format compliance unless that is the stated target;
- `segments.length == blanks.length + 1`;
- the completed full text can be reconstructed mechanically;
- language and translation fields are meaningful;
- broad claims such as “general intelligence” or “reasoning ability” are not made from one item.
