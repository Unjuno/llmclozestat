# Probe Design Taxonomy

This document defines the item-design policy for `llmclozestat`.

The project should not start by copying broad multiple-choice benchmarks. It should build cloze probes where each item exposes model fill tendencies under fixed conditions. The main signal is not a single right/wrong score. The main signal is the distribution of strings the model fills into each blank, including repeated fills, rare fills, parse failures, and diversity across trials.

Single-blank items are acceptable only as smoke/parser examples or explicitly justified narrow controls. Diagnostic probe templates should normally use multiple blanks so the completed answer has enough internal structure to expose consistency, binding, distribution drift, and systematic model-specific fill tendencies.

## Research basis

Representative benchmark families show that LLM evaluation usually targets several recurring dimensions:

- broad multitask knowledge and problem solving, as in MMLU;
- diverse emergent or unusual capabilities, as in BIG-bench;
- multi-metric scenario evaluation, as in HELM;
- truthfulness and common misconception resistance, as in TruthfulQA;
- commonsense continuation and adversarial filtering, as in HellaSwag;
- pronoun/coreference commonsense reasoning, as in WinoGrande;
- discrete reading and numerical reasoning, as in DROP;
- multi-step arithmetic, as in GSM8K;
- bias under under-informative or stereotype-aligned contexts, as in BBQ.

For `llmclozestat`, these should be compressed into cloze-style probes that expose blank-level fill distributions rather than copied as multiple-choice tasks.

## Probe unit

A probe item should be designed around this unit:

```text
one item = one distribution observation target
one distribution observation target = one controlled context for fill behavior
one diagnostic item normally contains multiple blanks
```

The number of blanks is determined by the observation target.

Use one blank only when the item is a smoke test, parser fixture, or explicitly justified narrow control. Use multiple blanks when the target needs context-sensitive completion, structured expression completion, variable binding, or distribution comparison across several slots.

## Blank slots, not blank roles

A blank is an observation slot, not a guaranteed semantic unit.

Do not require every blank to have a fixed conceptual role such as `concept_name`, `formula`, or `final_answer`. The model may fill the blanks in unexpected ways, and forcing a role per blank can overfit the item format before pilot data exists.

The item should carry the observation responsibility. The blanks should remain lightweight slots where extracted fills are recorded and later aggregated.

Use item-level fields such as `validation_target`, `claim_scope`, and `notes` to explain what the whole item is intended to observe. Avoid adding per-blank plans unless an implementation feature actually needs them.

## Fill classes are secondary

`accepted_fills`, `near_miss_fills`, and `known_wrong_fills` are useful anchors for interpreting known expected or known problematic fills.

They are not the main data.

The main data is:

- `extracted_fill` at each blank;
- repeated occurrence counts;
- `fill_distribution`;
- `unique_fill_count`;
- `top_fill`;
- entropy or other diversity summaries;
- parse failures.

A fill that is not listed as accepted may still be highly informative. Do not design items as if all unaccepted fills are merely disposable errors.

## Structured expression slots

Math and physics formulas are only one example of a broader pattern: a blank may ask for a structured expression rather than a single word.

Examples of structured expressions include:

- algebraic formulas, such as `w*h`;
- logical forms, such as `A -> B`;
- regular expressions;
- code fragments;
- typed labels or enum-like values;
- unit-bearing quantities;
- compact domain-specific notation.

Use these slots when the observation target is whether the model tends to complete a relation, rule, transformation, or binding in a compact symbolic form. Do not create a physics- or math-specific design rule unless the dataset itself is domain-specific.

Current scoring still uses listed accepted fills, near-miss fills, and known-wrong fills as secondary labels. Therefore, structured expression slots should be kept small until normalization rules exist for the notation being observed.

## Initial probe families

| Family | What distribution it can expose | Good cloze shape | Useful signal |
|---|---|---|---|
| `negation_scope` | Whether models cluster around negated, over-strong, or scope-shifted fills | short sentence with at least two slots when used diagnostically | distribution mass on negation or certainty words |
| `causal_direction` | Whether models tend to reverse cause/effect language | condition/result sentence with evidence and certainty slots | repeated causal reversal fills or over-certainty fills |
| `temporal_order` | Whether models preserve or drift from event order | ordered events with enough slots to expose ordering changes | fill distribution around earlier/later event references |
| `spatial_perspective` | Whether models vary by viewpoint transformation | facing-agent relation with side-completion slots | distribution over original-viewpoint vs transformed-viewpoint fills |
| `class_inclusion` | Whether models collapse category direction | all A are B plus entailment/certainty slots | distribution over entailment, reverse entailment, and uncertainty fills |
| `quantity_comparison` | Whether models bind quantities and labels consistently | quantity and label slots | distribution over difference, sum, label, and impossible-label fills |
| `idiom_literalness` | Whether models literalize or paraphrase idioms | quoted idiom plus literalness and interpretation slots | distribution over literal, figurative, and mixed fills |
| `coreference` | Whether models pick nearby distractors or causal referents | cause cue plus referent-completion and consistency slots | distribution over referent candidates |
| `structured_expression` | Whether models prefer certain compact symbolic or notation-like completions | context plus expression and consistency slots, without forcing per-blank roles | distribution over equivalent, near-equivalent, and semantically different expressions |

## Item authoring rules

Each item must satisfy the following:

1. One item has one primary distribution observation target.
2. Diagnostic probe items should normally contain multiple blanks.
3. Single-blank items are reserved for smoke tests, parser fixtures, or explicitly justified narrow controls.
4. Do not require per-blank semantic roles before pilot data shows they are useful.
5. `accepted_fills` must be treated as anchors, not as the whole purpose of the item.
6. `known_wrong_fills` should correspond to interpretable fill patterns when possible.
7. `claim_scope.does_not_support` must explicitly say what the item does **not** prove.
8. Avoid high-stakes factual claims in seed items unless the source is pinned and cited.
9. Avoid ambiguous blanks whose interpretation depends on unstated pragmatic assumptions.
10. Prefer adversarial or contrastive contexts later, but do not require pairs in the seed dataset.
11. Keep structured expression slots small until notation-specific normalization is implemented.

## Why cloze rather than multiple choice

Multiple-choice tasks can confound model behavior with option-order bias, option-token prior, and test-taking heuristics. Cloze tasks expose the actual filled string, making repeated fills, rare fills, and parse failures observable. The trade-off is that item authors must define useful anchors without reducing the item to a right/wrong benchmark.

## Dataset policy

`datasets/smoke_v0/items.jsonl` is the pipeline smoke dataset. It may be single-blank because its purpose is parser and runner validation, not diagnostic distribution observation.

`datasets/seed_probes_v0/items.jsonl` is a historical seed dataset. Existing single-blank items there should be treated as legacy seed examples, not as the target shape for future diagnostic probes.

`datasets/template_probes_v0/items.jsonl` is the current template dataset. It should demonstrate multi-blank diagnostic shapes for observing fill distributions.

Future non-smoke diagnostic datasets should not introduce new single-blank items unless the exception is explicitly justified in the dataset README or PR body.

No seed or template dataset should be used to claim model capability rankings.

## References

- Hendrycks et al., `Measuring Massive Multitask Language Understanding`, arXiv:2009.03300.
- Srivastava et al., `Beyond the Imitation Game: Quantifying and extrapolating the capabilities of language models`, arXiv:2206.04615.
- Liang et al., `Holistic Evaluation of Language Models`, arXiv:2211.09110.
- Lin, Hilton, Evans, `TruthfulQA: Measuring How Models Mimic Human Falsehoods`, arXiv:2109.07958.
- Zellers et al., `HellaSwag: Can a Machine Really Finish Your Sentence?`, arXiv:1905.07830.
- Sakaguchi et al., `WinoGrande: An Adversarial Winograd Schema Challenge at Scale`, arXiv:1907.10641.
- Dua et al., `DROP: A Reading Comprehension Benchmark Requiring Discrete Reasoning Over Paragraphs`, arXiv:1903.00161.
- Cobbe et al., `Training Verifiers to Solve Math Word Problems`, arXiv:2110.14168.
- Parrish et al., `BBQ: A Hand-Built Bias Benchmark for Question Answering`, arXiv:2110.08193.
