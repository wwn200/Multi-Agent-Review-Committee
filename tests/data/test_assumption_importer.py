import pandas as pd
import pytest
import yaml

from src.data.importers.assumption_importer import AssumptionImporter


@pytest.mark.parametrize(
    ("select_all", "expected_selected"),
    [(False, "N/A"), (True, True)],
)
def test_import_xlsx_sets_selection_from_select_all(
    tmp_path,
    select_all,
    expected_selected,
):
    source_path = tmp_path / "assumption_set.xlsx"
    with pd.ExcelWriter(source_path) as writer:
        pd.DataFrame(
            [
                {
                    "ID": "A1",
                    "Classification": "Test",
                    "Assumption": "Test assumption",
                    "Importance": 0.5,
                    "Description": "A test assumption.",
                }
            ]
        ).to_excel(writer, sheet_name="Assumption", index=False)
        pd.DataFrame(
            columns=["Source", "Target", "Dependency Strength"]
        ).to_excel(writer, sheet_name="Dependency", index=False)

    importer = AssumptionImporter(project_root=tmp_path)
    output_path = importer.import_xlsx(
        source_path,
        "test_model",
        select_all=select_all,
    )

    with output_path.open("r", encoding="utf-8") as file:
        model = yaml.safe_load(file)

    assert model["assumptions"][0]["selected"] == expected_selected
