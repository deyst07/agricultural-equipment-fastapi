from datetime import date, datetime, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.database.database import SessionLocal, init_db
from app.models.models import (
    AssignmentStatuses,
    Employees,
    Equipment,
    EquipmentModels,
    EquipmentStatuses,
    EquipmentTypes,
    Fields,
    FuelRecords,
    FuelTypes,
    MaintenanceRecords,
    MaintenanceTypes,
    Manufacturers,
    WorkAssignments,
    WorkTypes,
)
from app.models.sessions import Sessions
from app.models.users import Users


def get_or_create(db: Session, model, filters: dict, values: dict | None = None):
    item = db.scalar(select(model).filter_by(**filters))

    if item is None:
        item_data = {**filters, **(values or {})}
        item = model(**item_data)
        db.add(item)
        db.flush()

    return item


def has_records(db: Session, model) -> bool:
    count = db.scalar(select(func.count()).select_from(model))
    return count > 0


def seed_users(db: Session):
    get_or_create(
        db, Users, {"username": "admin"},
        {"password": hash_password("admin123"), "role": "admin"},
    )
    get_or_create(
        db, Users, {"username": "user"},
        {"password": hash_password("user123"), "role": "user"},
    )


def seed_data(db: Session):
    seed_users(db)

    assignment_statuses = {
        name: get_or_create(db, AssignmentStatuses, {"name": name})
        for name in ("Запланировано", "В работе", "Завершено")
    }

    equipment_statuses = {
        name: get_or_create(db, EquipmentStatuses, {"name": name})
        for name in ("В эксплуатации", "На обслуживании")
    }

    equipment_types = {
        name: get_or_create(
            db,
            EquipmentTypes,
            {"name": name},
            {"description": description},
        )
        for name, description in (
            ("Трактор", "Колёсная сельскохозяйственная техника."),
            ("Комбайн", "Техника для уборки сельскохозяйственных культур."),
            ("Сеялка", "Техника для посева семян."),
        )
    }

    fuel_types = {
        name: get_or_create(db, FuelTypes, {"name": name})
        for name in ("Дизельное топливо", "Бензин")
    }

    maintenance_types = {
        name: get_or_create(
            db,
            MaintenanceTypes,
            {"name": name},
            {"description": description},
        )
        for name, description in (
            ("Плановое ТО", "Плановое техническое обслуживание техники."),
            ("Замена масла", "Замена моторного масла и фильтров."),
            ("Ремонт", "Ремонт и устранение неисправностей."),
        )
    }

    work_types = {
        name: get_or_create(
            db,
            WorkTypes,
            {"name": name},
            {"description": description},
        )
        for name, description in (
            ("Вспашка", "Подготовка почвы к посеву."),
            ("Посев", "Посев сельскохозяйственных культур."),
            ("Уборка урожая", "Сбор выращенного урожая."),
        )
    }

    manufacturers = {
        name: get_or_create(
            db,
            Manufacturers,
            {"name": name},
            {"country": country},
        )
        for name, country in (
            ("МТЗ", "Беларусь"),
            ("Ростсельмаш", "Россия"),
            ("Amazone", "Германия"),
        )
    }

    employees = {
        "Иванов": get_or_create(
            db,
            Employees,
            {"phone": "+7 (900) 000-00-01"},
            {
                "last_name": "Иванов",
                "first_name": "Иван",
                "middle_name": "Сергеевич",
                "hire_date": date(2019, 3, 15),
                "is_active": True,
            },
        ),
        "Петров": get_or_create(
            db,
            Employees,
            {"phone": "+7 (900) 000-00-02"},
            {
                "last_name": "Петров",
                "first_name": "Алексей",
                "middle_name": "Андреевич",
                "hire_date": date(2020, 6, 1),
                "is_active": True,
            },
        ),
        "Сидорова": get_or_create(
            db,
            Employees,
            {"phone": "+7 (900) 000-00-03"},
            {
                "last_name": "Сидорова",
                "first_name": "Анна",
                "middle_name": "Викторовна",
                "hire_date": date(2021, 2, 10),
                "is_active": True,
            },
        ),
    }

    fields = {
        name: get_or_create(
            db,
            Fields,
            {"name": name},
            {"area_hectares": area, "location": location},
        )
        for name, area, location in (
            ("Северное поле", Decimal("120.50"), "Республика Татарстан, северный участок"),
            ("Центральное поле", Decimal("95.30"), "Республика Татарстан, центральный участок"),
            ("Южное поле", Decimal("86.70"), "Республика Татарстан, южный участок"),
        )
    }

    equipment_models = {
        "Беларус 82.1": get_or_create(
            db,
            EquipmentModels,
            {
                "manufacturer_id": manufacturers["МТЗ"].manufacturer_id,
                "model_name": "Беларус 82.1",
            },
            {
                "equipment_type_id": equipment_types["Трактор"].equipment_type_id,
                "description": "Универсально-пропашной трактор.",
            },
        ),
        "Беларус 1221.3": get_or_create(
            db,
            EquipmentModels,
            {
                "manufacturer_id": manufacturers["МТЗ"].manufacturer_id,
                "model_name": "Беларус 1221.3",
            },
            {
                "equipment_type_id": equipment_types["Трактор"].equipment_type_id,
                "description": "Колёсный трактор повышенной мощности.",
            },
        ),
        "Акрос 550": get_or_create(
            db,
            EquipmentModels,
            {
                "manufacturer_id": manufacturers["Ростсельмаш"].manufacturer_id,
                "model_name": "Акрос 550",
            },
            {
                "equipment_type_id": equipment_types["Комбайн"].equipment_type_id,
                "description": "Зерноуборочный комбайн.",
            },
        ),
        "D9 4000": get_or_create(
            db,
            EquipmentModels,
            {
                "manufacturer_id": manufacturers["Amazone"].manufacturer_id,
                "model_name": "D9 4000",
            },
            {
                "equipment_type_id": equipment_types["Сеялка"].equipment_type_id,
                "description": "Навесная механическая сеялка.",
            },
        ),
    }

    equipment = {
        "TR-SEED-001": get_or_create(
            db,
            Equipment,
            {"inventory_number": "TR-SEED-001"},
            {
                "model_id": equipment_models["Беларус 82.1"].model_id,
                "status_id": equipment_statuses["В эксплуатации"].status_id,
                "year_of_manufacture": 2020,
                "acquisition_date": date(2021, 5, 17),
                "engine_hours": Decimal("1250.5"),
            },
        ),
        "TR-SEED-002": get_or_create(
            db,
            Equipment,
            {"inventory_number": "TR-SEED-002"},
            {
                "model_id": equipment_models["Беларус 1221.3"].model_id,
                "status_id": equipment_statuses["В эксплуатации"].status_id,
                "year_of_manufacture": 2019,
                "acquisition_date": date(2020, 3, 10),
                "engine_hours": Decimal("2140.0"),
            },
        ),
        "CM-SEED-001": get_or_create(
            db,
            Equipment,
            {"inventory_number": "CM-SEED-001"},
            {
                "model_id": equipment_models["Акрос 550"].model_id,
                "status_id": equipment_statuses["В эксплуатации"].status_id,
                "year_of_manufacture": 2021,
                "acquisition_date": date(2022, 6, 5),
                "engine_hours": Decimal("960.0"),
            },
        ),
        "SD-SEED-001": get_or_create(
            db,
            Equipment,
            {"inventory_number": "SD-SEED-001"},
            {
                "model_id": equipment_models["D9 4000"].model_id,
                "status_id": equipment_statuses["В эксплуатации"].status_id,
                "year_of_manufacture": 2022,
                "acquisition_date": date(2023, 2, 20),
                "engine_hours": Decimal("430.0"),
            },
        ),
    }

    now = datetime.now().replace(microsecond=0)

    if not has_records(db, WorkAssignments):
        completed_start = now - timedelta(days=60)
        active_start = now - timedelta(days=3)

        completed_assignment = WorkAssignments(
            field=fields["Южное поле"],
            work_type=work_types["Вспашка"],
            employee=employees["Иванов"],
            status=assignment_statuses["Завершено"],
            planned_start=completed_start,
            planned_end=completed_start + timedelta(days=1),
            actual_start=completed_start + timedelta(hours=1),
            actual_end=completed_start + timedelta(hours=8),
            equipment=[equipment["TR-SEED-001"]],
        )

        active_assignment = WorkAssignments(
            field=fields["Северное поле"],
            work_type=work_types["Посев"],
            employee=employees["Петров"],
            status=assignment_statuses["В работе"],
            planned_start=active_start,
            planned_end=active_start + timedelta(days=6),
            actual_start=active_start + timedelta(hours=1),
            actual_end=None,
            equipment=[equipment["TR-SEED-002"], equipment["SD-SEED-001"]],
        )

        db.add_all([completed_assignment, active_assignment])
        db.flush()

    if not has_records(db, FuelRecords):
        db.add_all(
            [
                FuelRecords(
                    equipment=equipment["TR-SEED-001"],
                    fuel_type=fuel_types["Дизельное топливо"],
                    employee=employees["Иванов"],
                    fueled_at=now - timedelta(days=20),
                    volume_liters=Decimal("180.50"),
                    price_per_liter=Decimal("65.20"),
                ),
                FuelRecords(
                    equipment=equipment["TR-SEED-002"],
                    fuel_type=fuel_types["Дизельное топливо"],
                    employee=employees["Петров"],
                    fueled_at=now - timedelta(days=7),
                    volume_liters=Decimal("210.00"),
                    price_per_liter=Decimal("64.90"),
                ),
                FuelRecords(
                    equipment=equipment["CM-SEED-001"],
                    fuel_type=fuel_types["Дизельное топливо"],
                    employee=employees["Сидорова"],
                    fueled_at=now - timedelta(days=30),
                    volume_liters=Decimal("250.00"),
                    price_per_liter=Decimal("65.00"),
                ),
            ]
        )
        db.flush()

    if not has_records(db, MaintenanceRecords):
        db.add_all(
            [
                MaintenanceRecords(
                    equipment=equipment["TR-SEED-001"],
                    maintenance_type=maintenance_types["Плановое ТО"],
                    employee=employees["Иванов"],
                    performed_at=now - timedelta(days=90),
                    cost=Decimal("12500.00"),
                    engine_hours=Decimal("1100.0"),
                    notes="Плановое техническое обслуживание.",
                ),
                MaintenanceRecords(
                    equipment=equipment["CM-SEED-001"],
                    maintenance_type=maintenance_types["Замена масла"],
                    employee=employees["Петров"],
                    performed_at=now - timedelta(days=45),
                    cost=Decimal("19800.00"),
                    engine_hours=Decimal("800.0"),
                    notes="Замена моторного масла и фильтров.",
                ),
            ]
        )
        db.flush()


def main():
    init_db()

    with SessionLocal() as db:
        try:
            seed_data(db)
            db.commit()
        except Exception:
            db.rollback()
            raise

    print("Тестовые данные успешно подготовлены.")


if __name__ == "__main__":
    main()
