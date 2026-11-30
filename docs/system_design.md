# System Design

## Architecture

```text
Model XLSX                       Rubric XLSX
  Assumption sheet                Rubric sheet
  Dependency sheet (optional       General guidance (optional)
    with --select-all)             │
  Model context (optional)         ▼
          │                  Rubric importer
          ▼                         │
    Model importer                  ▼
          │                  config/rubrics/*.yaml
          ▼
    config/models/*.yaml
          │
          ├── unresolved selection ──> Gurobi optimizer
          │                            config/optimization.yaml
          ▼
Committee + role/background YAML
          │
          ▼
Evaluator committee
          │
          ├── selected assumption 1 ──> evaluator 1 ... evaluator N
          ├── selected assumption 2 ──> evaluator 1 ... evaluator N
          └── selected assumption S ──> evaluator 1 ... evaluator N
                                            │
                                            ▼
                                  Individual results
                                            │
                                            ▼
                          data/outputs/<run>/evaluation_result.xlsx
                                            │
                                            ▼
                            Result loader and visualizer
```

## Execution Sequence

`EvaluationWorkflow` performs these operations:

1. Loads the required committee configuration.
2. Loads the rubric and model configurations, importing either from its default
   XLSX location if the configuration is missing.
3. Validates the rubric and loads model context.
4. Resolves assumption selection. Any unresolved `selected: N/A` value triggers
   optimization using `config/optimization.yaml`; `update-assumption-set`
   forces optimization for an already resolved selection.
5. Builds the evaluator agents from committee role, background, and count
   settings.
6. Builds a task for each selected assumption using its ID, name, and
   description, plus the rubric's evaluation types and attributes.
7. Sends each selected assumption to every evaluator independently. After each
   individual assessment finishes, the workflow prints completed/total
   progress and a percentage.
8. Returns individual results. The CLI writes them to an Excel workbook.

If `S` assumptions are selected and the committee has `C` agents, the workflow
executes and returns `S * C` assessments. Unselected assumptions are skipped.
Progress is incremented after each agent finishes, not only after an entire
assumption is evaluated.

## Responsibility Boundaries

- Importers convert XLSX source files into YAML configuration files.
- Loaders read and validate persisted model and rubric configurations.
- The assumption loader invokes the optimizer for unresolved selections.
- The optimizer selects assumptions using importance, dependency influence,
  and questionnaire-burden limits.
- `WorkflowConfigLoader` reads committee membership and population counts.
- `EvaluatorAgentCommittee` loads profiles and samples individual agents.
- `EvaluationExecutor` performs one agent/assumption assessment and signals its
  completion to the workflow.
- `EvaluationWorkflow` coordinates selection, evaluation, and progress output.
- `EvaluationResultWriter` exports one row per assessment.
- `EvaluationVisualizer` aggregates and plots the saved results after the
  evaluation run.

Rubric evaluation types and attributes are dynamic. The evaluator response
schema, exported score columns, and visualizations are derived from the
selected rubric rather than from fixed dimension names.
