from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.equipment import EquipmentData


def test_valid_equipment(valid_equipment_data):
    data = EquipmentData(**valid_equipment_data)

    assert data.inventory_number == "TR-TEST-100"
    assert data.model_id == 1
    assert data.engine_hours == Decimal("1250.5")


def test_empty_inventory_number(valid_equipment_data):
    valid_equipment_data['inventory_number'] = "   "

    with pytest.raises(ValidationError):
        EquipmentData(**valid_equipment_data)


def test_invalid_model_id(valid_equipment_data):
    valid_equipment_data['model_id'] = 0

    with pytest.raises(ValidationError):
        EquipmentData(**valid_equipment_data)


def test_invalid_status_id(valid_equipment_data):
    valid_equipment_data['status_id'] = -1

    with pytest.raises(ValidationError):
        EquipmentData(**valid_equipment_data)


def test_invalid_year(valid_equipment_data):
    valid_equipment_data['year_of_manufacture'] = 1940

    with pytest.raises(ValidationError):
        EquipmentData(**valid_equipment_data)


def test_future_acquisition_date(valid_equipment_data):
    valid_equipment_data['acquisition_date'] = (
        date.today() + timedelta(days=1)
    )

    with pytest.raises(ValidationError):
        EquipmentData(**valid_equipment_data)


def test_negative_engine_hours(valid_equipment_data):
    valid_equipment_data['engine_hours'] = Decimal(-10)

    with pytest.raises(ValidationError):
        EquipmentData(**valid_equipment_data)


def test_inventory_number_max_length(valid_equipment_data):
    valid_equipment_data['inventory_number'] = "A" * 51

    with pytest.raises(ValidationError):
        EquipmentData(**valid_equipment_data)


def test_inventory_number_whitespace(valid_equipment_data):
    valid_equipment_data['inventory_number'] = "  TR-TEST-100  "

    data = EquipmentData(**valid_equipment_data)

    assert data.inventory_number == "TR-TEST-100"
