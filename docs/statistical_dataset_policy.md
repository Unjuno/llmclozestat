# Statistical Dataset Policy

This document defines what a statistical dataset must provide for LLMCLOZESTAT to support distributional analysis.

The goal is not to add another parser report. Parser evaluation fixtures protect extraction behavior. Statistical datasets should instead make the measured distribution, grouping scope, and allowed claims explicit.

## Core rule

A statistical dataset must be interpretable from its own item metadata plus recorded run conditions.

Do not require an unrecorded notebook, hidden rubric, external prompt, or mixed model stream to explain what the dataset measures.

## What the dataset provides

A statistical dataset should provide:

| Requirement | Purpose |
|---|---|
| stable item identities | Preserve longitudinal comparability. |
| explicit `primary_skill` values | Make aggregation groups meaningful. |
| explicit `claim_scope` | Prevent overclaiming from local probes. |
| accepted / near-miss / known-wrong fills | Make fill classes deterministic. |
| expected error patterns | Explain repeated wrong fills. |
| source or derivation notes when needed | Make domain probes auditable. |
| language and variant metadata | Avoid mixing non-equivalent variants. |
| multi-blank dependency metadata when needed | Avoid treating dependent blanks as independent concepts. |

The dataset should not decide model quality by itself. It supplies structured probes and expected interpretation boundaries.

## What aggregation may count

Aggregation may count:

- raw fill frequencies;
- accepted / near-miss / known-wrong / wrong / parse-fail rates;
- unique fill counts;
- entropy of fill distributions;
- repeated wrong fills;
- generic substitute frequency when explicitly classified;
- parse-fail and format-fail frequency;
- per-item and per-blank distributions;
- distributions grouped by stable condition hashes.

These are descriptive statistics. They are useful without a separate parser-evaluation report.

## What aggregation must not imply by default

A dataset result must not automatically imply:

- global model quality;
- general reasoning ability;
- training-data absence;
- exact training-data membership;
- benchmark contamination rate;
- broad domain expertise;
- superiority over another model without matched conditions.

Claims must stay inside `claim_scope` and recorded run conditions.

## Sample size policy

Each dataset may define a target trial count, but a run may exceed it.

Recommended metadata shape:

```json
{
  "statistical_plan": {
    "target_trials_per_item": 20,
    "minimum_trials_per_item": 10,
    "allow_extra_trials": true,
    "primary_summary": "fill_distribution",
    "secondary_summaries": ["entropy", "parse_fail_rate", "known_wrong_rate"],
    "interpretation_note": "Extra trials reduce sampling noise but can make tiny differences look stable. Report effect size and distribution shape, not only pass/fail."
  }
}
```

Increasing trial count usually reduces sampling error. It does not automatically make a difference practically important.

Prefer reporting:

- effect size;
- top-fill rate;
- entropy shift;
- known-wrong concentration;
- parse-fail rate;
- distributional change under matched conditions.

Do not treat a larger `n` as a license for broader claims.

## Matched-condition rule

Compare runs only when the following are compatible or intentionally varied:

- dataset hash;
- prompt template identity;
- parser config hash;
- generation config hash;
- model identity;
- quantization identity;
- backend/provider metadata;
- runtime model name;
- language and variant mapping.

If a field intentionally varies, state that it is the tested factor.

Examples:

| Comparison | Required control |
|---|---|
| same model, different quantization | same dataset/prompt/parser/generation; distinct model identity or repository policy for quantization. |
| same model, different prompt | same dataset/model/parser/generation; prompt condition is the tested factor. |
| different models | same dataset/prompt/parser/generation; separate model repositories or explicit model identities. |
| paraphrase variants | same probe family; variants must declare equivalence level. |

## Dataset tiers

Use tiers to avoid mixing smoke tests with statistical datasets.

| Tier | Meaning |
|---|---|
| `smoke` | Minimal execution and packaging check. Not for model claims. |
| `diagnostic` | Small targeted probe set for qualitative distribution inspection. |
| `statistical` | Designed for repeated trials and stable distribution summaries. |
| `benchmark_candidate` | Reviewed statistical dataset with stable versioning and stricter provenance. |

A smoke dataset may contain useful examples, but it is not a statistical dataset.

## Item independence

Do not assume blanks are independent merely because they appear as separate rows in aggregation.

Use metadata when dependencies exist:

- `depends_on` for blanks that depend on earlier blanks;
- `probe_id` for variants of the same underlying probe;
- `variant_id` for language or wording variants;
- `context_distance` for local vs cross-sentence dependencies.

Aggregation may still count each blank result, but interpretation must respect dependencies.

## Parser failures in statistical datasets

Parser failures are not discarded. They are part of the distribution.

A high parse-fail rate may indicate:

- weak prompt-contract following;
- too-difficult or ambiguous item wording;
- backend response formatting drift;
- parser boundary that is too strict for the intended dataset;
- model behavior that does not preserve non-blank source text.

Do not silently remove parse failures from the denominator.

## Minimum statistical dataset checklist

Before calling a dataset statistical, verify:

```text
[ ] dataset_id and version are stable
[ ] item_id values are unique
[ ] probe_id and variant_id are meaningful
[ ] primary_skill values are narrow and documented
[ ] claim_scope prevents broad claims
[ ] accepted_fills are deterministic
[ ] near_miss_fills are not silently accepted as correct
[ ] known_wrong_fills are documented when used
[ ] source_provenance or derivation exists when needed
[ ] expected error patterns are interpretable
[ ] target_trials_per_item is documented or inherited
[ ] extra trials are allowed or disallowed explicitly
[ ] aggregation grouping fields are known
[ ] parser failures remain in denominator
[ ] model comparisons require matched conditions
```

## Relation to parser extraction fixtures

Parser extraction fixtures test whether the extraction and scoring code behaves as specified.

Statistical datasets test model output distributions under fixed conditions.

Do not add a separate parser aggregate report unless it answers a real maintenance question. For now, fixture tests are enough for parser behavior.
