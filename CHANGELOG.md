All notable changes to this project will be documented in this file.

## [1.4.0] - 2026-11-29
A version dedicated to the ND team's data generation.

### Added
- Added per-assessment progress reporting to `evaluate-model`, showing completed/total evaluations and percentage as each agent finishes.

### Changed
- Relaxed input requirements for `import-model` with optional flag `--select-all`, allowing imports without assumption classifications, importance scores columns and dependency table.
- Updated technical documentation.


## [1.3.1] - 2026-11-29

### Added
- Expanded the supported AI model providers for assumption evaluation from OpenAI only to include **OpenAI, Anthropic Claude, Google Gemini, DeepSeek, and Alibaba Qwen**.
- Added the optional `--select-all` flag to `import-model` to mark every imported assumption as selected.

### Changed
- Remove the hard-coded evaluation type name in `task_template.yaml`.
- Remove the hard-coded evaluation type name in workflow(including `config.py` and `workflow.py`) to support reading evaluation type name form config when constructing task prompt.
- Remove the hard-coded evaluation type name in `evaluation_visualizer.py`.(Only generate the Key Assumptions Identification plot (the original Potential Impact vs. Fidelity scatter plot) when the rubric contains exactly two evaluation types.)
- Remove the hard-coded evaluation type name in test file.


## [1.3.0] - 2026-11-17

### Changed
- Updated the structure of input assumption Excel support given assumption Importance and dependency strength between assumptions.

### Added
- Added a optimization model for assumption set selection.
- Added the `update-assumption-set` CLI command to independently run assumption selection optimization and update the selected assumption set by adjusting optimization parameters as evaluation requirements change.
- Integrated assumption selection optimization into the assumption set loading process through the `_resolve_selection()` function in `assumption_loader.py`. This means that when loading a new assumption set, the selection optimization is automatically performed based on the configured optimization parameters. During normal workflow execution, optimization is automatically skipped for assumption sets where all assumptions have already been assigned a valid selected value (i.e., none are N/A), avoiding unnecessary re-optimization.


## [1.2.0] - 2026-09-22

### Changed
- Restructured evaluation result storage under `outputs/`. Each model-rubric-committee combination now has a dedicated output directory containing both the evaluation result file and its corresponding visualization figures.
- Updated `.gitignore` to exclude visualization `.png` files under the `outputs` directory from GitHub.

### Added
- Added an evaluation result visualization module under `src/visualization`.
- Added a scatter plot feature showing Potential Impact versus Fidelity scores.
- Added a heatmap feature showing evaluation types overview scores.
- Added a boxplot feature showing evaluation types scores distribution.
- Added a frequency plots showing evaluation attributes scores (1–5) distribution.
- Added a bar chart showing evaluation types scores by evaluator role.


## [1.1.0] - 2026-09-10

### Added
- Added evaluation result export functionality, storing results in Excel format.
- Added `assumption_id` to evaluation responses to distinguish results for different assumptions.

### Changed
- Evaluation types in the response template are now dynamically retrieved from the Rubric instead of being hard-coded.
- Evaluation type scores now support decimal values between 1 and 5, rounded to two decimal places.
- Evaluation type scores are calculated as weighted aggregations of attribute scores, with attribute weights determined by each agent based on its concerns and attention weights.


## [1.0.0] - 2026-08-23
This release establishes the first complete version of the model evaluation framework, integrating rubric processing, 
model assumption management, evaluator agent generation, and model evaluation into a unified workflow.

### Key Features
- Integrated end-to-end model evaluation workflow.
- Configurable evaluator committees with different roles and backgrounds.
- Structured rubric loading, validation, and prompt generation.
- Model assumption import and evaluation.
- YAML-based project configuration.
- CLI interfaces for importing rubrics and models and running model evaluation.

### Added
- Added an integrated evaluation workflow for orchestrating the complete model evaluation process.
- Added the import-model CLI interface for importing model assumption configurations.
- Added workflow tests covering the integrated evaluation process.
- Added support for YAML-based configuration across the project.

### Changed
- Updated the evaluate-model CLI interface to execute the integrated evaluation workflow.
- Updated rubric and model importers to generate YAML configuration files.
- Updated configuration loaders and related components to work with YAML-based configurations.
- Retained legacy JSON loading support for existing configuration files.
- Updated existing tests to reflect the YAML-based configuration format and integrated workflow.

### Documentation
- Updated the README to reflect the current project workflow, configuration structure, and available CLI interfaces.
- Updated project documentation under docs to reflect the new evaluation workflow and configuration architecture.

### Released
- This release establishes the first complete, integrated version of the model evaluation pipeline.


## [0.4.0] - 2026-08-21

### Added
- Added structured rubric loading, validation, and prompt generation.


## [0.3.0] - 2026-08-21

### Added
- Added a configurable evaluator profile framework with role and background definitions.
- Added YAML-based loading and combination of evaluator roles and backgrounds.
- Added stochastic evaluator profile sampling with configurable traits and attention weights.
- Added evaluator agent construction for individual evaluators and evaluator populations.
- Added structured system and user prompt generation based on evaluator profiles.
- Added LLM-based evaluation of model assumptions.
- Added API tests for evaluator generation and evaluation.


## [0.2.0] - 2026-08-14

### Added
- Added evaluation rubric import functionality, supporting the import of XLSX-based evaluation criteria and conversion to standardized JSON configurations.
- Added model assumption import functionality, supporting the import of XLSX-based assumption sets and conversion to standardized JSON configurations.


## [0.1.0] - 2026-08-13

### Added
- Added basic LLM client for OpenAI API integration.
- Added API connectivity test.
