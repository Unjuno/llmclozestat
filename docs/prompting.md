# Prompting Design

This document defines prompt construction for `llmclozestat`.

Prompting is separate from scoring. A prompt asks the model to produce a completed sentence. The parser and scorer decide whether the output can be extracted and accepted.

## Goals

The prompt should make the required output format clear while avoiding unnecessary assistance that changes the tested capability.

The prompt should:

- present the cloze task clearly;
- require every blank in the item to be filled;
- request the completed full sentence or completed full item text only;
- reject explanations, alternatives, Markdown, JSON wrappers, and answer labels;
- avoid four-choice style options;
- keep prompt templates stable across model comparisons;
- record prompt and rendering conditions in result records;
- separate format support from task support.

## Non-goals

The prompt should not:

- ask the model to explain its reasoning;
- ask the model to list alternatives;
- ask the model to output Markdown;
- ask the model to output JSON;
- ask the model to label answers with `answer:`, `blank_1:`, or similar wrappers;
- ask the model to output only the filled word unless a later mode explicitly tests that;
- use LLM judging;
- silently adapt prompts per model;
- hide prompt changes from result metadata.

## Prompt template identity

Each prompt template must have a stable `prompt_template_id`.

Current standard examples:

```text
fill_full_sentence_v2.ja
fill_full_sentence_v2.en
```

`fill_full_sentence_v1.*` identifies the earlier, less explicit full-sentence prompt contract. Do not reuse a `v1` template ID for the stricter contract.

Result records must store both template identity and prompt language:

```json
{
  "prompt_template_id": "fill_full_sentence_v2.ja",
  "prompt_language": "ja"
}
```

Changing the prompt wording changes the experimental condition. A changed prompt should receive a new template ID.

## Base prompt structure

The standard `fill_full_sentence_v2.*` template must be minimal, stable, and explicit about the output contract.

```text
# Task
Fill all blanks in the text.
Return only the completed full text.
Do not explain.
Do not list alternatives.
Do not use Markdown.
Do not use JSON wrappers.
Do not use labels such as 'answer:', 'blank_1:', or similar.
Do not leave any blank marker unfilled.
Preserve all non-blank source text exactly.
One model call produces one completed text output.

# Problem
{text_with_rendered_blank}
```

For Japanese datasets, a Japanese prompt can be used if metadata records `prompt_language = ja`. It must preserve the same contract:

- fill all blanks;
- return only the completed full text;
- do not explain;
- do not list alternatives;
- do not use Markdown;
- do not use JSON wrappers;
- do not use answer labels;
- do not leave blank markers unfilled;
- preserve all non-blank source text exactly;
- produce one completed text output per model call.

## Output contract

The standard output is exactly one completed full sentence or full item text.

If a response contains the right fill but does not output the completed full text, it should fail the completed-text output contract.

A response should also fail the standard output contract if it uses any of these forms instead of the completed text itself:

- explanation text;
- alternative lists;
- Markdown wrappers;
- JSON wrappers;
- labels such as `answer:`, `blank_1:`, or similar;
- partial answers that fill only some blanks;
- output that leaves any blank marker unfilled.

## Blank rendering

`text_with_blanks` is for authoring and review. Prompt builders may render blank markers differently.

Recommended initial rendering:

```text
（　　　）
```

Scoring must rely on `segments`, not the rendered blank marker.

`blank_rendering` is an experimental condition and must be recorded in result and environment records.

## Support modes

Prompt support must be explicit. It should be recorded in result records.

Recommended modes:

| support_mode | Meaning |
|---|---|
| `zero` | No examples. Only task instruction and problem. |
| `format_shot` | Examples only teach the output format, not the target skill. |
| `task_shot` | Examples teach the same or similar task skill. |
| `control_shot` | Examples test whether generic examples change behavior. |
| `mixed_shot` | Combination of format and task examples. |

Early implementation should start with `zero` and `format_shot`.

## Format-shot examples

Format-shot examples should teach only that the model must output the completed full sentence.

They should not overlap with the target probe's skill. They should not be counted as evidence for the target capability.

## Task-shot caution

Task-shot examples may improve performance by teaching the skill being tested.

That is allowed only when the run explicitly records:

```json
{
  "support_mode": "task_shot",
  "f_shot": 3
}
```

Do not mix zero-shot and task-shot results in the same aggregate without grouping by `support_mode` and `f_shot`.

## Prompt stability rules

For comparable runs:

- use the same `prompt_template_id`;
- use the same `prompt_language`;
- use the same `blank_rendering`;
- use the same examples for shot-based modes;
- record `support_mode` and `f_shot`;
- do not silently patch the prompt for weak models.

If a model cannot follow the output format under the fixed prompt, that is part of the measurement.

## Language policy

Language-specific variants may use prompts in the same language as the item.

However, prompt language is an experimental condition. Record it as `prompt_language` and usually also encode it in `prompt_template_id`.

Do not compare prompt-language changes as if they were only item-language effects.

## Prompt metadata

Result records must preserve at least:

```json
{
  "prompt_template_id": "fill_full_sentence_v2.ja",
  "prompt_language": "ja",
  "support_mode": "zero",
  "f_shot": 0,
  "blank_rendering": "（　　　）"
}
```

Optional later fields:

```json
{
  "prompt_hash": "sha256:...",
  "rendered_prompt_path": "optional/path.txt"
}
```

Storing full rendered prompts for every trial may be expensive. A prompt hash can be enough if templates and inputs are versioned.

## Initial recommendation

Start with:

```text
prompt_template_id = fill_full_sentence_v2.ja
prompt_language = ja
support_mode = zero
f_shot = 0
blank_rendering = （　　　）
```

Add `format_shot` only if too many models fail to produce parseable output.

Do not add `task_shot` until the zero-shot and format-shot baselines are established.
