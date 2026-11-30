# Agent Design

## Agent Composition

Each evaluator agent combines:

1. A configured role, such as product manager or risk manager.
2. Role expertise and a default evaluation perspective.
3. An optional organizational or industry background.
4. Sampled traits, attention weights, concerns, and evidence preferences.
5. A prompt builder that creates system and user prompts.
6. An LLM client selected through `config/setting.yaml`.

Role and background definitions are stored under `config/agents/roles/` and `config/agents/backgrounds/`. A committee entry's `count` creates that many
independent agents, for example `product_manager_001` and `product_manager_002`.

## Prompt Construction

The system prompt contains the evaluator identity, background, expertise, attention perspective, concerns, rubric, and output requirements. Rubric types and attributes are inserted dynamically, so the required response fields match the selected rubric.

The user prompt contains the model context, the task template, and the current assumption target (ID, name, and description). Every evaluator receives the same context, rubric, and target; their profiles provide different perspectives.

The task template in `config/task_template.yaml` uses these placeholders:

- `{evaluation_target}` for the current assumption.
- `{evaluation_types}` for the rubric's distinct evaluation types.
- `{evaluation_attributes}` for the attributes grouped by type.

## Scoring and Response

Each rubric attribute receives an integer score from 1 to 5. For each
evaluation type, the agent also returns a score from 1 to 5, rounded to two
decimal places. This type score is a weighted aggregation of its attribute
scores; the agent determines the weights based on its concerns and attention
weights. The response includes a rationale for the assessment.

The JSON response shape is derived from the rubric. For example:

```json
{
  "system_quality": {
    "score": 4.25,
    "accuracy": 4,
    "robustness": 5
  },
  "rationale": "..."
}
```

Type and attribute names are normalized to lowercase underscore-separated
field names in the response. The result writer stores one row per
assumption/evaluator pair with `assumption_id`, `evaluator_id`, one score column
per evaluation type, one column per attribute, and `rationale`. Column names
for scores use the form `<type>-score`; attribute columns use
`<type>-<attribute>`.

## Evaluation Results

Each in-memory `EvaluationResult` contains:

- `assumption_id` identifying the evaluated assumption.
- `evaluator_id` identifying the committee agent.
- `response` containing the generated response.
- `raw_response` retaining the raw provider response.

The executor does not aggregate evaluator results. `evaluate-model` reports
progress after each individual agent/assumption pair completes, then exports
the individual results. Aggregation and visualization are separate operations.
