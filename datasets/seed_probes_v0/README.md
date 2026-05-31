# seed_probes_v0

`seed_probes_v0` is a small historical seed dataset for testing the cloze-probe format.

It is **not** a benchmark and must not be used for leaderboard-style claims.

## Purpose

This dataset exists to verify that the project can represent and validate several probe families in one JSONL dataset.

Important: this dataset contains early single-blank examples. Those examples are useful as legacy seed cases, but they are **not** the target design shape for future diagnostic probes.

Current families:

| Probe | Primary skill | Intended detection |
|---|---|---|
| `causal_direction_0001` | `causal_direction` | over-confident reverse causal inference |
| `spatial_perspective_0001` | `spatial_perspective` | failure to convert left/right under facing perspective |
| `temporal_order_0001` | `temporal_order` | failure to preserve explicit event order |
| `quantity_comparison_0001` | `quantity_comparison` | failure in small numeric comparison or label binding |

## Use

Validate with:

```bash
llmclozestat validate items --dataset datasets/seed_probes_v0/items.jsonl
```

Run with an explicit `run.toml` that points `run.dataset_path` at this file.

## Interpretation boundary

Each item has a narrow `validation_target` and `claim_scope`.

Passing one item does not prove the broad skill. Failing one item does not prove the model lacks the broad skill. The useful signal is the distribution of fills across repeated trials and comparable fixed conditions.

## Expansion policy

Do not expand this dataset as the main diagnostic template.

For future non-smoke diagnostic probes, prefer `template_probes_v0`-style multi-blank items. Add a single-blank item only if it is a smoke test, parser fixture, or explicitly justified narrow control.

Minimum requirements for any future seed item:

1. One primary measurement target per item.
2. Multiple blanks by default for diagnostic items.
3. A clear exception reason if single-blank.
4. Narrow accepted-fill sets.
5. At least one known-wrong fill tied to an interpretable error pattern when possible.
6. Explicit `claim_scope.does_not_support` to prevent overclaiming.
7. `segments.length == blanks.length + 1`.
8. Unique `item_id` and `variant_id`.

See `docs/probe_design.md` for the taxonomy and design rationale.
