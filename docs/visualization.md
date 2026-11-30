# Evaluation Visualization

`EvaluationVisualizer` creates plots from an evaluation result workbook. It is
implemented in `src/visualization/evaluation_visualizer.py` and uses
`EvaluationResultLoader` to resolve result directories and workbook paths.
Evaluation types and attributes are discovered from the result columns, so plot
content follows the rubric used for the evaluation.

## Command-Line Usage

Run the visualization command from the project root. The positional argument
can be a run directory name or an explicit workbook path:

```bash
python main.py visualize-result <run_name_or_workbook_path> \
  --aggregation mean
```

`--aggregation` accepts `mean` or `median` and controls the aggregation of
individual evaluator scores for assumption-level plots. For example:

```bash
python main.py visualize-result min_model_nd_minimum_committee \
  --aggregation median
```

All PNG files are saved beside `evaluation_result.xlsx` in the result
directory.

## Generated Visualizations

The visualizer generates these plots using score fields found in the workbook:

| Output | Visualization | Purpose |
| --- | --- | --- |
| `assessment_scores_by_assumption.png` | Assumption score plot | Shows the aggregated evaluation-type scores for each assumption. With exactly two evaluation types it plots one score on each axis; otherwise it shows the type scores by assumption. |
| `assessment_dimension_heatmap.png` | Assumption score heatmap | Shows aggregated scores for every assumption and evaluation type. |
| `<type>_score_distribution.png` | Score distribution | Shows individual evaluator scores for an evaluation type by assumption. |
| `<type>_<attribute>_score_distribution.png` | Attribute frequency | Shows the frequency of integer scores 1 through 5 for a rubric attribute. |
| `agent_role_score_comparison.png` | Evaluator-role comparison | Compares mean evaluation-type scores by evaluator role. |

The `<type>` and `<attribute>` filename parts are derived from normalized
rubric labels. For example, `Potential Impact` and `Risk` produce
`potential_impact_risk_score_distribution.png`. The two assumption-level plots
are rubric-generic; they do not require specific evaluation type names.

## Result Workbook Fields

Each row represents one evaluator's result for one assumption. The writer
includes these common columns:

| Column | Used by |
| --- | --- |
| `assumption_id` | Assumption-level plots and score distributions. |
| `evaluator_id` | Evaluator-role comparison. |
| `<type>-score` | Aggregated dimension plots and role comparison. |
| `<type>-<attribute>` | Attribute score frequency plots. |
| `rationale` | Evaluator explanation; not used in plots. |

Type and attribute labels are normalized to lowercase underscore-separated
field names before export. For example, a `Potential Impact` type with an
`Importance` attribute produces `potential_impact-score` and
`potential_impact-importance` columns. Attribute scores are integer values from
1 through 5; frequency plots include all five score positions even if a score
has no observations.

Evaluator roles are extracted from `evaluator_id` by removing a trailing
numeric identifier after an underscore. For example, `product_manager_001`
becomes `product_manager`. The role comparison chart averages the dimension
scores across result rows for each extracted role.

## Python API

To load a workbook and create a single plot:

```python
from src.visualization import EvaluationVisualizer

visualizer = EvaluationVisualizer()
results = visualizer.load_results(
    "data/outputs/min_model_nd_minimum_committee/evaluation_result.xlsx"
)
aggregated = visualizer.aggregate_by_assumption(results, method="mean")
figure = visualizer.plot_assumption_assessment_heatmap(
    aggregated,
    show=False,
)
figure.savefig("assessment_dimension_heatmap.png", dpi=300)
```

To generate and save the complete set of plots beside a result workbook:

```python
output_paths = visualizer.plot_result_file(
    "min_model_nd_minimum_committee",
    aggregation="mean",
    show=False,
)
```

The returned mapping associates each generated plot name with its output path.
