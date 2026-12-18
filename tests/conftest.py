from datetime import date
from decimal import Decimal

import pytest


@pytest.fixture
def valid_equipment_data():
    return {
        'inventory_number': "TR-TEST-100",
        'model_id': 1,
        'status_id': 1,
        'year_of_manufacture': 2020,
        'acquisition_date': date(2021, 5, 17),
        'engine_hours': Decimal("1250.5"),
    }

@pytest.fixture
def valid_equipment_row():
    return {
        'inventory_number': "ETL-TEST-001",
        'model_id': "1",
        'status_id': "1",
        'year_of_manufacture': "2020",
        'acquisition_date': "2021-05-17",
        'engine_hours': "1250.5",
    }
