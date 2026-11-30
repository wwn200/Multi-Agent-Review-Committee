# Configuration Reference

## Model Workbook

The default source workbook is:

```text
data/model/<model_name>/assumption_set.xlsx
```

The required `Assumption` sheet uses these exact column names:

| Column | Required for normal import | Meaning |
| --- | --- | --- |
| `ID` | Yes | Unique assumption identifier. |
| `Classification` | Yes | Assumption category. |
| `Assumption` | Yes | Assumption name. |
| `Importance` | Yes | Importance score from 0 to 1, used by selection optimization. |
| `Description` | Yes | Description supplied to evaluators. |

Normal imports also require a `Dependency` sheet with `Source`, `Target`, and
`Dependency Strength` columns. Dependency strengths must be between 0 and 1;
source and target values must reference assumption IDs. The `Model` sheet is
optional and contains one context item per row in its first column.

Use `--select-all` when classification, importance, and dependency information
is unavailable:

```bash
python main.py import-model <model_name> --select-all
```

In this mode, `ID`, `Assumption`, and `Description` remain required.
Classification and importance columns may be omitted; their imported defaults
are `N/A` and `0.0`, respectively. The `Dependency` sheet may be omitted and
will produce an empty dependency list. Every imported assumption is marked
selected, so normal evaluation does not run selection optimization for that
model. Without `--select-all`, all normal-import requirements still apply.

The importer writes the normalized model to:

```text
config/models/<model_name>.yaml
```

The YAML contains the assumption-set name, version, context, assumptions, and
dependencies. Each assumption stores its ID, classification, name, description,
importance, and selected state.

## Assumption Selection

`config/optimization.yaml` controls the Gurobi selection model:

| Parameter | Meaning |
| --- | --- |
| `Q_max` | Maximum questionnaire burden. |
| `a` | Fixed burden for each selected assumption. |
| `alpha` | Weight of the supplied importance score versus normalized outgoing dependency influence; must be between 0 and 1. |

An unresolved `selected: N/A` value triggers optimization when a model is
loaded. `update-assumption-set` forces optimization even when selections have
already been assigned:

```bash
python main.py update-assumption-set <model_name>
```

This operation requires a working Gurobi installation and license. It updates
the model YAML with the resulting boolean selection values.

## Rubric Workbook

The default source workbook is:

```text
data/evaluation_rubric/<rubric_name>.xlsx
```

The required `Rubric` sheet has these columns:

| Column | Meaning |
| --- | --- |
| `Type` | Evaluation type or dimension. |
| `Attribute` | Scored criterion within the type. |
| `Question` | Prompt question for the criterion. |
| `Score-1` through `Score-5` | Description for each integer score from 1 to 5. |

Types and attributes are read from the workbook and used to construct the
evaluator prompt and response schema; their names are not fixed in the code.
An optional `General` sheet may contain one guidance item per row in its first
column.

The importer writes the rubric to:

```text
config/rubrics/<rubric_name>.yaml
```

## Committee Configuration

Committee files are stored in `config/committee/`. Each entry creates the
specified number of evaluator agents:

```yaml
committee_name: test_committee
committee:
  - role: product_manager
    background: manufacturing
    count: 2
  - role: risk_manager
    background: manufacturing
    count: 2
```

`role` must refer to a file in `config/agents/roles/`. `background` is optional
and, when provided, must refer to a file in `config/agents/backgrounds/`.
`count` must be a positive integer. Committee configurations are required and
are not imported automatically.

## Task Template

`config/task_template.yaml` defines the task text shared by evaluators. The
template must contain all of these placeholders:

| Placeholder | Replaced with |
| --- | --- |
| `{evaluation_target}` | Current assumption ID, name, and description. |
| `{evaluation_types}` | The distinct evaluation types in the selected rubric. |
| `{evaluation_attributes}` | Each type and its rubric attributes. |

## LLM Settings

Configure the provider and model in `config/setting.yaml`:

```yaml
llm:
  provider: openai
  default_model: <provider-model-name>
```

Supported provider names and aliases are:

| Provider | Accepted names | API key environment variable |
| --- | --- | --- |
| OpenAI | `openai` | `OPENAI_API_KEY` |
| Anthropic Claude | `anthropic` | `ANTHROPIC_API_KEY` |
| Google Gemini | `gemini`, `google` | `GEMINI_API_KEY` or `GOOGLE_API_KEY` |
| DeepSeek | `deepseek` | `DEEPSEEK_API_KEY` |
| Alibaba Qwen | `qwen`, `qianwen`, `dashscope` | `DASHSCOPE_API_KEY`, `QWEN_API_KEY`, or `QIANWEN_API_KEY` |

Store the chosen key in the project `.env` file. OpenAI, DeepSeek, and Qwen use
the `openai` SDK; Anthropic requires the `anthropic` package and Gemini requires
`google-genai`. DeepSeek and Qwen use OpenAI-compatible chat-completions APIs.

## Import and Evaluation Commands

Run commands from the project root:

```bash
python main.py import-rubric <rubric_name>
python main.py import-model <model_name>
python main.py import-model <model_name> --select-all
python main.py evaluate-model <committee_name> <model_name> <rubric_name>
python main.py update-assumption-set <model_name>
```

The evaluation command attempts to import a missing model or rubric from its
default XLSX source location. It does not automatically create or import a
missing committee configuration. Import a model with `--select-all` beforehand
if the source workbook omits classification, importance, or dependency inputs.

## Results Commands

`evaluate-model` writes one row per selected-assumption/evaluator pair to:

```text
data/outputs/<model>_<rubric>_<committee>/evaluation_result.xlsx
```

Load a result workbook or run directory with:

```bash
python main.py import-result <run_name_or_workbook_path>
```

Visualize a result using mean or median aggregation for assumption-level
scores:

```bash
python main.py visualize-result <run_name_or_workbook_path> --aggregation mean
```

See `visualization.md` for dynamically generated plot names and details.
