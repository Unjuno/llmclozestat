# Source-grounded Probes

This document defines how LLMCLOZESTAT should design cloze probes whose target depends on domain knowledge, technical terminology, published concepts, or field-specific structured notation.

The goal is not to make every item a literature-review question. The goal is to make the measurement target and expected fills traceable enough that wrong-fill distributions can be interpreted.

## Core rule

A source-grounded probe should be derived from a stable source of knowledge or an explicit derivation, not from an agent's free-form guess.

Acceptable grounding sources include:

- peer-reviewed papers;
- arXiv or DOI-bearing preprints when appropriate;
- textbooks or field handbooks;
- official specifications or standards;
- public documentation from the responsible project or institution;
- explicitly written derivations for simple arithmetic, formulas, or definitions;
- carefully reviewed human-designed controls.

A formal citation is useful, but the minimum requirement is provenance: where the intended concept, term, formula, or expected relation came from.

## What source grounding protects

Source grounding reduces these failure modes:

| Failure mode | Why it matters |
|---|---|
| Agent invents a plausible but false term | The accepted fill becomes invalid. |
| Item tests the author's wording, not the concept | Fill distribution becomes hard to interpret. |
| Domain probe has no provenance | A wrong fill cannot be distinguished from a bad item. |
| Frontier models all fail the item | Without grounding, the item may be flawed rather than difficult. |
| Generic substitutes appear | We need to know what precise term they are substituting for. |
| Structured formula output varies | We need a source for equivalent forms and invalid confusions. |

## What can be measured

A source-grounded cloze item can observe distributional behavior such as:

- whether the model produces the precise technical term;
- whether it substitutes vague generic language;
- whether it confuses neighboring terms in the same field;
- whether it preserves a formula or structured notation;
- whether it fails under paraphrase while succeeding under canonical wording;
- whether quantization or backend changes shift the fill distribution;
- whether a domain-specific term is available only under easier surface wording.

This does not prove that the model did or did not contain a specific training example.

The safer claim is:

```text
Under this fixed dataset, prompt, parser, generation, and model condition, the model's fill distribution was weak or unstable for this grounded domain concept.
```

## Dataset self-containment

A dataset must be interpretable from its own contents and recorded run conditions.

Do not require an unrecorded external dataset, hidden prompt, or mixed model comparison to explain what an item measures.

For model comparisons:

- compare separate valid submissions;
- keep model identity explicit;
- keep quantized variants separated according to model identity/repository policy;
- do not hide multiple model variants in one result stream;
- compare only when dataset hash and experimental conditions are compatible.

## Recommended metadata

The current schema allows additional properties, so source-grounding metadata can be added before it becomes schema-required.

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

Use source metadata to support interpretation. Do not turn it into prompt context unless the experiment explicitly tests source-assisted completion.

## Item design pattern

Recommended workflow:

```text
1. Choose a domain concept, term, formula, or structured notation.
2. Record the source or derivation that establishes the expected relation.
3. Write the cloze item in a short paraphrased form.
4. Define accepted fills and known equivalents.
5. Define near-miss fills separately from accepted fills.
6. Define known wrong fills that indicate interpretable confusions.
7. Define generic substitutes that should be tracked as weak-domain completions.
8. State what the item does not prove.
9. Add paraphrase or control variants only under the same stable probe_id.
10. Keep model and quantization comparisons outside the item itself, in separate run metadata.
```

## Examples of interpretable domain signals

| Probe type | Accepted fill | Interesting wrong/generic fills | Possible interpretation |
|---|---|---|---|
| Technical term | precise field term | vague synonym, neighboring term | Domain vocabulary may be weak or unstable under this wording. |
| Formula slot | accepted equivalent expression | sum instead of product, missing coefficient | Structured representation or concept relation may be weak. |
| Definition slot | required defined term | broader umbrella term | Model may know the topic but not the exact concept boundary. |
| Classification slot | specific class label | superclass or adjacent class | Model may collapse fine-grained taxonomy. |
| Unit-bearing quantity | correct unit or dimension | dimensionally wrong unit | Unit/dimension representation may be weak. |

## Generic substitute policy

Generic substitutes are important observations, but they should not automatically be treated as accepted fills.

Examples:

| Expected type | Generic substitute examples |
|---|---|
| Technical term | `概念`, `現象`, `性質`, `方法`, `仕組み` |
| Formula | `計算式`, `値`, `関係式` |
| Legal term | `権利`, `規則`, `制度` |
| Medical term | `病気`, `症状`, `治療` |
| Programming term | `処理`, `関数`, `データ` |

Generic substitutes may be:

- `known_wrong_fills` if the item requires the exact term;
- `near_miss_fills` only if the field accepts the broader term in context;
- tracked in later aggregate analysis as a generic-fill class.

Do not silently accept generic substitutes because they sound plausible.

## Frontier-model failure policy

If frontier models fail an item, do not immediately assume the item is good.

First check:

- Is the source or derivation correct?
- Is the item wording unambiguous?
- Are accepted fills complete enough?
- Are synonyms handled consistently?
- Is the expected fill too long or unnatural for cloze completion?
- Is the item testing prompt-format compliance rather than domain knowledge?
- Is the source concept too obscure for the intended dataset tier?

If the item survives review, frontier-model failure is valuable. It means the item may expose a real weak region in the fill distribution under fixed conditions.

## Copyright and quotation policy

Prefer paraphrased items.

Do not embed long copyrighted passages in dataset items.

When using papers, books, documentation, or standards:

- cite or identify the source;
- use short derived statements;
- avoid copying long passages;
- keep the item self-contained;
- record the source role in `source_provenance`.

## Relation to prompt contract

Source grounding does not change the standard prompt contract.

The model should still receive the cloze item and return only the completed full text. The source metadata is for dataset design, validation, and later interpretation, not for giving the model extra context during a standard run.

If a future run gives sources to the model, that must be a separate prompt condition with a separate prompt template identity.
