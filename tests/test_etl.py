from datetime import date

import pytest

from app.etl.importer import extract_csv, transform_equipment


def test_extract_csv_reads_rows(tmp_path):
    file = tmp_path / "equipment.csv"
    file.write_text(
        "inventory_number,model_id,status_id,year_of_manufacture,acquisition_date,engine_hours\n"
        "TEST-001,1,1,2020,2021-05-17,1250.5\n",
        encoding="utf-8"
    )

    required_columns = {
        "inventory_number",
        "model_id",
        "status_id",
        "year_of_manufacture",
        "acquisition_date",
        "engine_hours",
    }

    rows = extract_csv(file, required_columns)

    assert len(rows) == 1
    assert rows[0]["inventory_number"] == "TEST-001"


def test_extract_csv_rejects_missing_columns(tmp_path):
    file = tmp_path / "equipment.csv"
    file.write_text(
        "inventory_number,model_id\nTEST-001,1\n",
        encoding="utf-8"
    )

    required_columns = {"inventory_number", "model_id", "status_id"}

    with pytest.raises(ValueError):
        extract_csv(file, required_columns)


def test_extract_csv_rejects_empty_file(tmp_path):
    file = tmp_path / "equipment.csv"
    file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError):
        extract_csv(file, {"inventory_number"})


@pytest.mark.parametrize(
    "inventory_number",
    [
        "",
        " " * 5,
        "A" * 51,
    ]
)
def test_transform_equipment_rejects_invalid_inventory_number(inventory_number):
    rows = [
        {
            "inventory_number": inventory_number,
            "model_id": "1",
            "status_id": "1",
            "year_of_manufacture": "2020",
            "acquisition_date": "2021-05-17",
            "engine_hours": "100.0",
        }
    ]

    clean, errors = transform_equipment(rows, db=None)

    assert len(clean) == 0
    assert len(errors) == 1

@pytest.mark.parametrize(
    "field, value",
    [
        ("year_of_manufacture", "1940"),
        ("year_of_manufacture", str(date.today().year + 1)),
        ("engine_hours", "-10"),
        ("engine_hours", "NaN"),
        ("acquisition_date", "не дата"),
        ("acquisition_date", str(date.today().replace(year=date.today().year + 1))),
    ]
)
def test_transform_equipment_rejects_invalid_data(field, value):
    row = {
        "inventory_number": "TEST-INVALID",
        "model_id": "1",
        "status_id": "1",
        "year_of_manufacture": "2020",
        "acquisition_date": "2021-05-17",
        "engine_hours": "100.0",
    }
    row[field] = value

    clean, errors = transform_equipment([row], db=None)

    assert len(clean) == 0
    assert len(errors) == 1
