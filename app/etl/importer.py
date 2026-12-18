import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.models import (
    Employees,
    Equipment,
    EquipmentModels,
    EquipmentStatuses,
    FuelRecords,
    FuelTypes,
)


def extract_csv(path: Path, required_columns: set):
    with path.open(encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV-файл пустой или не содержит заголовков.")

        missing_columns = required_columns - set(reader.fieldnames)

        if missing_columns:
            raise ValueError(
                f"В CSV отсутствуют столбцы {', '.join(sorted(missing_columns))}"
            )

        return list(reader)

def transform_fuel_records(rows, db: Session):
    clean = []
    errors = []

    for row_number, row in enumerate(rows, start=2):
        try:
            try:
                equipment_id = int(row['equipment_id'])
                fuel_type_id = int(row['fuel_type_id'])
                employee_id = int(row['employee_id'])
            except (ValueError, TypeError):
                raise ValueError("ID техники, вида топлива и сотрудника должны быть целыми числами.")

            try:
                volume_liters = Decimal(row['volume_liters'])
                price_per_liter = Decimal(row['price_per_liter'])
            except (InvalidOperation, TypeError):
                raise ValueError("Объём топлива и цена должны быть числами.")

            try:
                fueled_at = datetime.strptime(
                    row['fueled_at'],
                    '%Y-%m-%d %H:%M:%S'
                )
            except (ValueError, TypeError):
                raise ValueError(
                    "Дата заправки должна иметь формат ГГГГ-ММ-ДД ЧЧ:ММ:СС."
                )

            if not volume_liters.is_finite() or not price_per_liter.is_finite():
                raise ValueError("Числовые значения должны быть конечными.")

            if equipment_id <= 0 or fuel_type_id <= 0 or employee_id <= 0:
                raise ValueError("ID должны быть положительными числами.")

            if volume_liters <= 0:
                raise ValueError("Объем топлива должен быть больше нуля.")

            if price_per_liter < 0:
                raise ValueError("Цена за литр не может быть отрицательной.")

            if fueled_at > datetime.now():
                raise ValueError("Дата заправки не может быть в будущем.")

            equipment = db.get(Equipment, equipment_id)
            fuel_type = db.get(FuelTypes, fuel_type_id)
            employee = db.get(Employees, employee_id)

            if equipment is None:
                raise ValueError(f'Техника с ID {equipment_id} не найдена.')

            if fuel_type is None:
                raise ValueError(f'Вид топлива с ID {fuel_type_id} не найден.')

            if employee is None:
                raise ValueError(f'Сотрудник с ID {employee_id} не найден.')

            clean.append({
                'equipment_id': equipment_id,
                'fuel_type_id': fuel_type_id,
                'employee_id': employee_id,
                'fueled_at': fueled_at,
                'volume_liters': volume_liters,
                'price_per_liter': price_per_liter,
            })

        except (ValueError, KeyError, TypeError, InvalidOperation) as error:
            errors.append({
                'row': row_number,
                'message': str(error),
            })

    return clean, errors

def transform_equipment(rows, db: Session):
    clean = []
    errors = []

    seen_inventory_numbers = set()

    for row_number, row in enumerate(rows, start=2):
        try:
            inventory_number = (row['inventory_number'] or '').strip()

            if not inventory_number:
                raise ValueError("Инвентарный номер не может быть пустым.")

            if len(inventory_number) > 50:
                raise ValueError("Инвентарный номер не должен превышать 50 символов.")

            if inventory_number in seen_inventory_numbers:
                raise ValueError(
                    f"Инвентарный номер {inventory_number} повторяется в CSV."
                )

            try:
                model_id = int(row['model_id'])
                status_id = int(row['status_id'])
                year_of_manufacture = int(row['year_of_manufacture'])
            except (ValueError, TypeError):
                raise ValueError("ID модели, статус и год должны быть целыми числами.")

            try:
                engine_hours = Decimal(row['engine_hours'])
            except (InvalidOperation, TypeError):
                raise ValueError("Моточасы должны быть числом.")

            try:
                acquisition_date = date.fromisoformat(row['acquisition_date'])
            except (ValueError, TypeError):
                raise ValueError("Дата приобретения должна иметь формат ГГГГ-ММ-ДД.")

            if model_id <= 0 or status_id <= 0:
                raise ValueError("ID модели и статуса должны быть положительными.")

            if year_of_manufacture < 1950 or year_of_manufacture > date.today().year:
                raise ValueError("Некорректный год производства.")

            if not engine_hours.is_finite() or engine_hours < 0:
                raise ValueError("Моточасы должны быть конечным неотрицательным числом.")

            if acquisition_date > date.today():
                raise ValueError("Дата приобретения не может быть в будущем.")

            existing = db.query(Equipment).filter(
                Equipment.inventory_number == inventory_number
            ).first()

            if existing:
                raise ValueError(
                    f"Техника с инвентарным номером {inventory_number} уже существует."
                )

            model = db.get(EquipmentModels, model_id)
            status = db.get(EquipmentStatuses, status_id)

            if model is None:
                raise ValueError(f"Модель с ID {model_id} не найдена.")

            if status is None:
                raise ValueError(f"Статус с ID {status_id} не найден.")

            clean.append({
                'inventory_number': inventory_number,
                'model_id': model_id,
                'status_id': status_id,
                'year_of_manufacture': year_of_manufacture,
                'acquisition_date': acquisition_date,
                'engine_hours': engine_hours,
            })

            seen_inventory_numbers.add(inventory_number)

        except (ValueError, KeyError, TypeError) as error:
            errors.append({
                'row': row_number,
                'message': str(error),
            })

    return clean, errors


def load_fuel_records(db: Session, records):
    try:
        db.add_all([
            FuelRecords(**record)
            for record in records
        ])

        db.commit()

        return len(records)

    except Exception:
        db.rollback()
        raise

def load_equipment(db: Session, records):
    try:
        db.add_all([
            Equipment(**record)
            for record in records
        ])

        db.commit()

        return len(records)

    except Exception:
        db.rollback()
        raise

def run_fuel_records_etl(db: Session, path: Path):
    required_columns = {
            'equipment_id',
            'fuel_type_id',
            'employee_id',
            'fueled_at',
            'volume_liters',
            'price_per_liter',
        }

    rows = extract_csv(path, required_columns)

    clean, errors = transform_fuel_records(rows, db)

    if not clean:
        return {
            'status': 'error',
            'extracted': len(rows),
            'loaded': 0,
            'rejected': len(errors),
            'errors': errors,
        }

    loaded = load_fuel_records(db, clean)

    return {
        'status': 'success',
        'extracted': len(rows),
        'loaded': loaded,
        'rejected': len(errors),
        'errors': errors,
    }

def run_equipment_etl(db: Session, path: Path):
    required_columns = {
        'inventory_number',
        'model_id',
        'status_id',
        'year_of_manufacture',
        'acquisition_date',
        'engine_hours',
    }

    rows = extract_csv(path, required_columns)

    clean, errors = transform_equipment(rows, db)

    if not clean:
        return {
            'status': 'error',
            'extracted': len(rows),
            'loaded': 0,
            'rejected': len(errors),
            'errors': errors,
        }

    loaded = load_equipment(db, clean)

    return {
        'status': 'success',
        'extracted': len(rows),
        'loaded': loaded,
        'rejected': len(errors),
        'errors': errors,
    }
