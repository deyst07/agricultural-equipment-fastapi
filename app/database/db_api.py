from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.models import (
    Equipment,
    EquipmentModels,
    EquipmentStatuses,
    WorkAssignments,
)


def get_equipment_by_id(db: Session, equipment_id: int) -> Equipment | None:
    stmt = (
        select(Equipment)
        .options(
            joinedload(Equipment.model),
            joinedload(Equipment.status),
            selectinload(Equipment.assignment).options(
                joinedload(WorkAssignments.field),
                joinedload(WorkAssignments.work_type),
                joinedload(WorkAssignments.employee),
                joinedload(WorkAssignments.status),
            ),
        )
        .where(Equipment.equipment_id == equipment_id)
    )
    return db.scalar(stmt)

def get_equipment_stats(db: Session):
    stats = []
    for characteristic, column in (
            ("Год выпуска", Equipment.year_of_manufacture),
            ("Дата приобретения", Equipment.acquisition_date),
            ("Моточасы", Equipment.engine_hours),
    ):
        row = db.execute(
            select(func.avg(column), func.max(column), func.min(column))
        ).one()

        stats.append({"characteristic": characteristic, "avg": row[0], "max": row[1], "min": row[2]})

    return stats

def create_equipment(db: Session, data):
    equipment_data = data.model_dump()

    model = db.get(EquipmentModels, equipment_data["model_id"])
    if model is None:
        raise ValueError("Выбранная модель техники не существует.")

    status = db.get(EquipmentStatuses, equipment_data["status_id"])
    if status is None:
        raise ValueError("Выбранный статус не существует.")

    existing = db.scalar(
        select(Equipment).where(
            Equipment.inventory_number == equipment_data["inventory_number"]
        )
    )

    if existing:
        raise ValueError("Техника с таким инвентарным номером уже существует.")

    equipment = Equipment(**equipment_data)

    db.add(equipment)
    db.commit()
    db.refresh(equipment)

    return equipment

def update_equipment(db: Session, equipment_id: int, data):
    equipment = db.get(Equipment, equipment_id)

    if equipment is None:
        return None

    equipment_data = data.model_dump()

    model = db.get(EquipmentModels, equipment_data["model_id"])
    if model is None:
        raise ValueError("Выбранная модель техники не существует.")

    status = db.get(EquipmentStatuses, equipment_data["status_id"])
    if status is None:
        raise ValueError("Выбранный статус не существует.")

    existing = db.scalar(
        select(Equipment).where(
            Equipment.inventory_number == equipment_data["inventory_number"],
            Equipment.equipment_id != equipment_id
        )
    )

    if existing:
        raise ValueError("Такой инвентарный номер уже используется.")

    for key, value in equipment_data.items():
        setattr(equipment, key, value)

    db.commit()
    db.refresh(equipment)

    return equipment

def delete_equipment(db: Session, equipment_id: int):
    equipment = db.get(Equipment, equipment_id)

    if equipment is None:
        return False

    if (
        equipment.assignment
        or equipment.fuel_records
        or equipment.maintenance_records
    ):
        raise ValueError(
            "Нельзя удалить технику, связанную с историей эксплуатации."
        )

    db.delete(equipment)
    db.commit()

    return True

def get_equipment_form_data(db: Session):
    models = db.scalars(
        select(EquipmentModels)
        .options(joinedload(EquipmentModels.manufacturer))
        .order_by(EquipmentModels.model_name)
    ).all()

    statuses = db.scalars(
        select(EquipmentStatuses)
        .order_by(EquipmentStatuses.name)
    ).all()

    return models, statuses
