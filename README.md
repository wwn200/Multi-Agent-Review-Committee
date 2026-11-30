# Multi-Agent Evaluation Agent

A configurable multi-agent framework for evaluating model assumptions against rubrics from multiple evaluator perspectives.

## Overview

The application imports model assumptions and evaluation rubrics, builds a committee of evaluator agents from configurable roles and backgrounds, and
evaluates each selected assumption independently with every committee member. Individual results are saved to Excel and can be visualized afterward.

## Features

- Multi-provider LLM support for OpenAI, Anthropic, Google Gemini, DeepSeek, and Alibaba Qwen.
- Configurable evaluator committees with role, background, and population settings.
- Rubric-driven prompts and score schemas, including custom evaluation types and attributes.
- Assumption selection optimization using importance scores, dependency strengths, and configurable questionnaire-burden parameters.
- `--select-all` model imports for workbooks without classification, importance columns or a dependency sheet.
- Per-assessment progress output during `evaluate-model`.
- Excel result export and rubric-driven result visualizations.

## Requirements and Setup

- Python 3.10 or newer.
- Dependencies from `requirements.txt`.
- A provider SDK and API key for the selected LLM provider. The OpenAI SDK is included in `requirements.txt`; install `anthropic` for Anthropic or
  `google-genai` for Gemini. DeepSeek and Qwen use the OpenAI-compatible SDK.
- A Gurobi installation and valid license when assumption-selection optimization is needed.

Install the project dependencies with:

```bash
python -m pip install -r requirements.txt
```

Set the provider and model in `config/setting.yaml`, then put the corresponding API key in the project `.env` file. See `docs/configuration.md` for supported
provider aliases and environment variable names.

## Configuration

Project configuration is stored under `config/`:

```text
config/
  agents/                   Evaluator role and background YAML files
  committee/                Evaluator committee YAML files
  models/                   Imported assumption-set YAML files
  rubrics/                  Imported rubric YAML files
  optimization.yaml         Assumption-selection parameters
  setting.yaml              LLM provider and model
  task_template.yaml        Evaluation task template
```

See `docs/configuration.md` for workbook formats and configuration details.

## Command-Line Usage

Run commands from the project root.

Import a rubric from `data/evaluation_rubric/<rubric_name>.xlsx`:

```bash
python main.py import-rubric <rubric_name>
```

Import assumptions from `data/model/<model_name>/assumption_set.xlsx`:

```bash
python main.py import-model <model_name>
```

By default, the workbook needs classification and importance columns and a dependency sheet. To import every assumption as selected without those inputs (only data generation prupose),
use:

```bash
python main.py import-model <model_name> --select-all
```

Run or force a refresh of assumption selection (when adjusting optimization parameters):

```bash
python main.py update-assumption-set <model_name>
```

Evaluate selected assumptions with a configured committee and rubric:

```bash
python main.py evaluate-model <committee_name> <model_name> <rubric_name>
```

Progress is printed after every individual agent assessment as completed/total and as a percentage. The total is the number of selected assumptions multiplied
by the number of committee agents. Results are saved to
`data/outputs/<model>_<rubric>_<committee>/evaluation_result.xlsx`.

Load a result workbook or run directory for inspection:

```bash
python main.py import-result <run_name_or_workbook_path>
```

Generate visualizations from a result workbook or run directory:

```bash
python main.py visualize-result <run_name_or_workbook_path> \
  --aggregation mean
```

The aggregation option accepts `mean` or `median` and applies to assumption-level visualizations. Figures are saved beside the result workbook.
See `docs/visualization.md` for generated files and the Python API.

## Workflow

1. Set the required committee configuration.
2. Load the model and rubric; missing imported configurations are imported from their default XLSX source locations.
3. Optimize assumption selection if any assumption has an unresolved `selected: N/A` value. Models imported with `--select-all` are already selected and skip this optimization during normal evaluation.
4. Build one evaluation task per selected assumption and send it to each committee agent independently.
5. Print progress as each individual assessment finishes and save the results to an Excel workbook.
6. Optionally load and visualize the saved results.


## Testing

Run the test suite with:

```bash
python -m pytest
```

## Project Status

Version 1.4.0 supports the complete evaluation pipeline, from XLSX imports and assumption selection through multi-agent assessment, Excel export, and
visualization.
