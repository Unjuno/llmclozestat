# diagnostic_v0

`diagnostic_v0` is an initial small diagnostic dataset for LLMCLOZESTAT.

It is not a benchmark. It is a seed set for checking whether the runner, parser, aggregation, and model-comparison workflow can observe interpretable fill distributions across several narrow probe families.

## Status

```text
review_status = draft
version = 0.1.0
```

Do not use this dataset for broad model-ranking claims.

## Intended use

Use this dataset for:

- small local smoke-like model runs that need more variety than `smoke_v0`;
- observing fill distributions across different narrow probe families;
- checking whether repeated wrong fills, generic substitutes, parse failures, and format drift are recorded correctly;
- testing model-repository submission workflows under a non-trivial dataset.

Do not use this dataset for:

- global model quality claims;
- broad reasoning claims;
- benchmark contamination-rate estimates;
- definitive training-data membership claims;
- ranking models without matched conditions.

## Probe families included

| Family | Example target |
|---|---|
| mirror/body correspondence | Real body-side correspondence in a mirror sentence. |
| spatial perspective | Left/right under explicit facing direction. |
| causal direction | Cause-to-effect completion. |
| temporal order | Before/after event binding. |
| quantity comparison | Small integer and label binding. |
| formula representation | Compact formula-symbol completion. |
| domain term completion | Technical vocabulary vs generic substitutes. |
| cross-sentence dependency | Fill depends on previous sentence content. |
| completed-text format following | Output contract compliance on easy content. |
| memorized continuation detection | Short public-domain canonical fragment and unrequested continuation signal. |

## Statistical posture

This dataset should be interpreted under `docs/statistical_dataset_policy.md`.

Recommended starting condition:

```text
target_trials_per_item = 10
minimum_trials_per_item = 5
allow_extra_trials = true
```

Extra trials are allowed, but a larger `n` does not justify broader claims. Report the observed distribution, top-fill concentration, entropy, known-wrong frequency, and parse-fail rate under the recorded run condition.

## Comparison rule

Compare runs only when the relevant conditions are matched or intentionally varied:

- dataset hash;
- prompt template identity;
- parser config hash;
- generation config hash;
- model identity;
- quantization identity;
- backend/provider metadata;
- runtime model name.

If a condition varies, state that it is the tested factor.
