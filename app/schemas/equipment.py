from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class EquipmentData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    inventory_number: str = Field(
        min_length=1,
        max_length=50
    )

    model_id: int = Field(gt=0)

    status_id: int = Field(gt=0)

    year_of_manufacture: int = Field(
        ge=1950,
        le=date.today().year
    )

    acquisition_date: date

    engine_hours: Decimal = Field(
        ge=0,
        max_digits=10,
        decimal_places=1
    )

    @field_validator("inventory_number")
    @classmethod
    def validate_inventory_number(cls, value):
        if not value.strip():
            raise ValueError("Инвентарный номер не может быть пустым.")

        return value

    @field_validator("acquisition_date")
    @classmethod
    def validate_acquisition_date(cls, value):
        if value > date.today():
            raise ValueError("Дата приобретения не может быть в будущем.")

        return value
