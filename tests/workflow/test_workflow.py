from __future__ import annotations

from types import SimpleNamespace

from src.data.loaders.assumption_loader import AssumptionLoader
from src.workflow.config import WorkflowConfigLoader
from src.workflow.workflow import EvaluationWorkflow


class FakeLLMClient:
    """Capture evaluator requests without making an API call."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        self.calls.append((system_prompt, user_prompt))
        return "evaluation response"


def test_workflow_evaluates_each_assumption_with_each_committee_member():
    client = FakeLLMClient()
    workflow = EvaluationWorkflow(client, seed=42)

    results = workflow.run(
        committee_config="test_committee",
        model_name="cutting_stock_model",
        rubric_name="test_rubric",
    )

    committee_config = WorkflowConfigLoader().load(
        committee_name="test_committee",
        model="cutting_stock_model",
        rubric="test_rubric",
    )
    model = AssumptionLoader().load("cutting_stock_model")
    committee_size = sum(
        member.count for member in committee_config.committee
    )

    expected_evaluations = len(model["assumptions"]) * committee_size
    assert len(results) == expected_evaluations
    assert len(client.calls) == expected_evaluations

    first_system_prompt, first_user_prompt = client.calls[0]
    assert "test_rubric" not in first_system_prompt
    assert model["context"][0] in first_user_prompt
    assert "ID: S1" in first_user_prompt
    assert "Name: Production Time Insensitivity" in first_user_prompt
    assert "Description: Products are assumed" in first_user_prompt

    last_user_prompt = client.calls[-1][1]
    assert "ID: C2" in last_user_prompt
    assert "Name: Restricted Search Space" in last_user_prompt
    assert all(result.response == "evaluation response" for result in results)

    print("\n=== Assumption S1 First Agent Evaluation Result ===")
    print(results[0].response)

    print("\n=== Assumption C2 Last Agent Evaluation Result ===")
    print(results[-1].response)


def test_workflow_uses_types_from_selected_rubric_in_task(monkeypatch):
    workflow = EvaluationWorkflow(FakeLLMClient())
    rubric = {
        "scale": {"min": 1, "max": 5},
        "criteria": [
            {
                "type": "System Stability",
                "attribute": "Failure Resistance",
                "scores": {1: "low"},
            },
            {
                "type": "Verification Traceability",
                "attribute": "Auditability",
                "scores": {1: "low"},
            },
            {
                "type": "System Stability",
                "attribute": "Recovery Time",
                "scores": {1: "low"},
            },
        ],
    }
    model = {
        "context": [],
        "assumptions": [
            {
                "id": "A1",
                "name": "Test assumption",
                "description": "A test description.",
                "selected": True,
            }
        ],
    }
    tasks = []

    monkeypatch.setattr(
        workflow.config_loader,
        "load",
        lambda **kwargs: SimpleNamespace(
            rubric="custom_rubric",
            model="test_model",
        ),
    )
    monkeypatch.setattr(workflow.rubric_loader, "load", lambda name: rubric)
    monkeypatch.setattr(workflow.model_loader, "load", lambda name: model)
    monkeypatch.setattr(workflow, "_build_committee", lambda config: [])
    monkeypatch.setattr(
        workflow.executor,
        "run",
        lambda **kwargs: tasks.append(kwargs["task"]) or [],
    )

    workflow.run(
        committee_config="test_committee",
        rubric_name="custom_rubric",
        model_name="test_model",
    )

    assert len(tasks) == 1
    assert "System Stability, Verification Traceability" in tasks[0]
    assert (
        "System Stability: Failure Resistance, Recovery Time; "
        "Verification Traceability: Auditability"
    ) in tasks[0]


def test_workflow_reports_progress_for_each_selected_assessment(
    monkeypatch,
    capsys,
):
    workflow = EvaluationWorkflow(FakeLLMClient())
    rubric = {
        "scale": {"min": 1, "max": 5},
        "criteria": [
            {
                "type": "Quality",
                "attribute": "Accuracy",
                "scores": {1: "low"},
            }
        ],
    }
    model = {
        "context": [],
        "assumptions": [
            {
                "id": "A1",
                "name": "First",
                "description": "First.",
                "selected": True,
            },
            {
                "id": "A2",
                "name": "Second",
                "description": "Second.",
                "selected": True,
            },
            {
                "id": "A3",
                "name": "Skipped",
                "description": "Skipped.",
                "selected": False,
            },
        ],
    }
    agents = [
        SimpleNamespace(
            evaluate=lambda **kwargs: SimpleNamespace(
                assumption_id=kwargs["assumption_id"]
            )
        )
        for _ in range(2)
    ]

    monkeypatch.setattr(
        workflow.config_loader,
        "load",
        lambda **kwargs: SimpleNamespace(rubric="rubric", model="model"),
    )
    monkeypatch.setattr(
        workflow.rubric_loader,
        "load",
        lambda name: rubric,
    )
    monkeypatch.setattr(
        workflow.model_loader,
        "load",
        lambda name: model,
    )
    monkeypatch.setattr(
        workflow.task_template_loader,
        "load",
        lambda: "{evaluation_target} {evaluation_types} {evaluation_attributes}",
    )
    monkeypatch.setattr(workflow, "_build_committee", lambda config: agents)

    results = workflow.run(
        committee_config="committee",
        rubric_name="rubric",
        model_name="model",
    )

    assert len(results) == 4
    assert capsys.readouterr().out.splitlines() == [
        "Assessment progress: 1/4 (25.0%)",
        "Assessment progress: 2/4 (50.0%)",
        "Assessment progress: 3/4 (75.0%)",
        "Assessment progress: 4/4 (100.0%)",
    ]
