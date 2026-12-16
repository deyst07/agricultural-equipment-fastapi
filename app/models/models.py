# sqlacodegen postgresql+psycopg2://username:password@localhost:5432/agricultural_equipment_db --outfile app/models/models.py
import datetime
import decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKeyConstraint,
    Identity,
    Integer,
    Numeric,
    PrimaryKeyConstraint,
    String,
    Table,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class AssignmentStatuses(Base):
    __tablename__ = 'assignment_statuses'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_assignment_statuses_name'),
        PrimaryKeyConstraint('status_id', name='pk_assignment_statuses'),
        UniqueConstraint('name', name='uq_assignment_statuses_name')
    )

    status_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    work_assignments: Mapped[list['WorkAssignments']] = relationship('WorkAssignments', back_populates='status')


class AuditLog(Base):
    __tablename__ = 'audit_log'
    __table_args__ = (
        CheckConstraint("operation::text = ANY (ARRAY['INSERT'::character varying, 'UPDATE'::character varying, 'DELETE'::character varying]::text[])", name='ck_audit_log_operation'),
        PrimaryKeyConstraint('audit_id', name='audit_log_pkey')
    )

    audit_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    table_name: Mapped[str] = mapped_column(String(100), nullable=False)
    operation: Mapped[str] = mapped_column(String(10), nullable=False)
    record_id: Mapped[str] = mapped_column(Text, nullable=False)
    changed_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    changed_by: Mapped[str] = mapped_column(Text, nullable=False, server_default=text('CURRENT_USER'))
    old_data: Mapped[object | None] = mapped_column(JSONB)
    new_data: Mapped[object | None] = mapped_column(JSONB)


class Employees(Base):
    __tablename__ = 'employees'
    __table_args__ = (
        CheckConstraint('hire_date <= CURRENT_DATE', name='ck_employees_hire_date'),
        CheckConstraint('length(TRIM(BOTH FROM first_name)) > 0', name='ck_employees_first_name'),
        CheckConstraint('length(TRIM(BOTH FROM last_name)) > 0', name='ck_employees_last_name'),
        CheckConstraint('middle_name IS NULL OR length(TRIM(BOTH FROM middle_name)) > 0', name='ck_employees_middle_name'),
        CheckConstraint("phone IS NULL OR phone::text ~ '^\\+?[0-9 ()-]{7,20}$'::text", name='ck_employees_phone'),
        PrimaryKeyConstraint('employee_id', name='pk_employees'),
        UniqueConstraint('phone', name='employees_phone_key')
    )

    employee_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    hire_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))
    middle_name: Mapped[str | None] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20))

    work_assignments: Mapped[list['WorkAssignments']] = relationship('WorkAssignments', back_populates='employee')
    fuel_records: Mapped[list['FuelRecords']] = relationship('FuelRecords', back_populates='employee')
    maintenance_records: Mapped[list['MaintenanceRecords']] = relationship('MaintenanceRecords', back_populates='employee')


class EquipmentStatuses(Base):
    __tablename__ = 'equipment_statuses'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_equipment_statuses_name'),
        PrimaryKeyConstraint('status_id', name='pk_equipment_statuses'),
        UniqueConstraint('name', name='uq_equipment_statuses_name')
    )

    status_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    equipment: Mapped[list['Equipment']] = relationship('Equipment', back_populates='status')


class EquipmentTypes(Base):
    __tablename__ = 'equipment_types'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_equipment_types_name'),
        PrimaryKeyConstraint('equipment_type_id', name='pk_equipment_types'),
        UniqueConstraint('name', name='uq_equipment_types_name')
    )

    equipment_type_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    equipment_models: Mapped[list['EquipmentModels']] = relationship('EquipmentModels', back_populates='equipment_type')


class Fields(Base):
    __tablename__ = 'fields'
    __table_args__ = (
        CheckConstraint('area_hectares > 0::numeric', name='ck_fields_area'),
        CheckConstraint('length(TRIM(BOTH FROM location)) > 0', name='ck_fields_location'),
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_fields_name'),
        PrimaryKeyConstraint('field_id', name='pk_fields'),
        UniqueConstraint('name', name='uq_fields_name')
    )

    field_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    area_hectares: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False)

    work_assignments: Mapped[list['WorkAssignments']] = relationship('WorkAssignments', back_populates='field')


class FuelTypes(Base):
    __tablename__ = 'fuel_types'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_fuel_types_name'),
        PrimaryKeyConstraint('fuel_type_id', name='pk_fuel_types'),
        UniqueConstraint('name', name='uq_fuel_types_name')
    )

    fuel_type_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    fuel_records: Mapped[list['FuelRecords']] = relationship('FuelRecords', back_populates='fuel_type')


class MaintenanceTypes(Base):
    __tablename__ = 'maintenance_types'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_maintenance_types_name'),
        PrimaryKeyConstraint('maintenance_type_id', name='pk_maintenance_types'),
        UniqueConstraint('name', name='uq_maintenance_types_name')
    )

    maintenance_type_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    maintenance_records: Mapped[list['MaintenanceRecords']] = relationship('MaintenanceRecords', back_populates='maintenance_type')


class Manufacturers(Base):
    __tablename__ = 'manufacturers'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_manufacturers_name'),
        PrimaryKeyConstraint('manufacturer_id', name='pk_manufacturers'),
        UniqueConstraint('name', name='uq_manufacturers_name')
    )

    manufacturer_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    country: Mapped[str | None] = mapped_column(String(100))

    equipment_models: Mapped[list['EquipmentModels']] = relationship('EquipmentModels', back_populates='manufacturer')


t_v_equipment_maintenance_history = Table(
    'v_equipment_maintenance_history', Base.metadata,
    Column('maintenance_id', Integer),
    Column('inventory_number', String(50)),
    Column('model_name', String(150)),
    Column('maintenance_type', String(100)),
    Column('employee_name', Text),
    Column('performed_at', DateTime),
    Column('engine_hours', Numeric(10, 1)),
    Column('cost', Numeric(12, 2)),
    Column('notes', Text)
)


class WorkTypes(Base):
    __tablename__ = 'work_types'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM name)) > 0', name='ck_work_types_name'),
        PrimaryKeyConstraint('work_type_id', name='pk_work_types'),
        UniqueConstraint('name', name='uq_work_types_name')
    )

    work_type_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    work_assignments: Mapped[list['WorkAssignments']] = relationship('WorkAssignments', back_populates='work_type')


class EquipmentModels(Base):
    __tablename__ = 'equipment_models'
    __table_args__ = (
        CheckConstraint('length(TRIM(BOTH FROM model_name)) > 0', name='ck_equipment_models_name'),
        ForeignKeyConstraint(['equipment_type_id'], ['equipment_types.equipment_type_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_equipment_models_type'),
        ForeignKeyConstraint(['manufacturer_id'], ['manufacturers.manufacturer_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_equipment_models_manufacturer'),
        PrimaryKeyConstraint('model_id', name='pk_equipment_models'),
        UniqueConstraint('manufacturer_id', 'model_name', name='uq_equipment_models_manufacturer_model')
    )

    model_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    manufacturer_id: Mapped[int] = mapped_column(Integer, nullable=False)
    equipment_type_id: Mapped[int] = mapped_column(Integer, nullable=False)
    model_name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)

    equipment_type: Mapped['EquipmentTypes'] = relationship('EquipmentTypes', back_populates='equipment_models')
    manufacturer: Mapped['Manufacturers'] = relationship('Manufacturers', back_populates='equipment_models')
    equipment: Mapped[list['Equipment']] = relationship('Equipment', back_populates='model')


class WorkAssignments(Base):
    __tablename__ = 'work_assignments'
    __table_args__ = (
        CheckConstraint('actual_end IS NULL OR actual_start IS NOT NULL AND actual_end > actual_start', name='ck_work_assignments_actual_dates'),
        CheckConstraint('planned_end > planned_start', name='ck_work_assignments_planned_dates'),
        ForeignKeyConstraint(['employee_id'], ['employees.employee_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_work_assignments_employee'),
        ForeignKeyConstraint(['field_id'], ['fields.field_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_work_assignments_field'),
        ForeignKeyConstraint(['status_id'], ['assignment_statuses.status_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_work_assignments_status'),
        ForeignKeyConstraint(['work_type_id'], ['work_types.work_type_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_work_assignments_work_type'),
        PrimaryKeyConstraint('assignment_id', name='pk_work_assignments')
    )

    assignment_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    field_id: Mapped[int] = mapped_column(Integer, nullable=False)
    work_type_id: Mapped[int] = mapped_column(Integer, nullable=False)
    employee_id: Mapped[int] = mapped_column(Integer, nullable=False)
    status_id: Mapped[int] = mapped_column(Integer, nullable=False)
    planned_start: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    planned_end: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    actual_start: Mapped[datetime.datetime | None] = mapped_column(DateTime)
    actual_end: Mapped[datetime.datetime | None] = mapped_column(DateTime)

    employee: Mapped['Employees'] = relationship('Employees', back_populates='work_assignments')
    field: Mapped['Fields'] = relationship('Fields', back_populates='work_assignments')
    status: Mapped['AssignmentStatuses'] = relationship('AssignmentStatuses', back_populates='work_assignments')
    work_type: Mapped['WorkTypes'] = relationship('WorkTypes', back_populates='work_assignments')
    equipment: Mapped[list['Equipment']] = relationship('Equipment', secondary='assignment_equipment', back_populates='assignment')


class Equipment(Base):
    __tablename__ = 'equipment'
    __table_args__ = (
        CheckConstraint('acquisition_date <= CURRENT_DATE', name='ck_equipment_acquisition_date'),
        CheckConstraint('engine_hours >= 0::numeric', name='ck_equipment_engine_hours'),
        CheckConstraint('length(TRIM(BOTH FROM inventory_number)) > 0', name='ck_equipment_inventory_number'),
        CheckConstraint('year_of_manufacture >= 1950 AND year_of_manufacture <= EXTRACT(year FROM CURRENT_DATE)::integer', name='ck_equipment_year'),
        ForeignKeyConstraint(['model_id'], ['equipment_models.model_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_equipment_model'),
        ForeignKeyConstraint(['status_id'], ['equipment_statuses.status_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_equipment_status'),
        PrimaryKeyConstraint('equipment_id', name='pk_equipment'),
        UniqueConstraint('inventory_number', name='uq_equipment_inventory_number')
    )

    equipment_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    inventory_number: Mapped[str] = mapped_column(String(50), nullable=False)
    model_id: Mapped[int] = mapped_column(Integer, nullable=False)
    status_id: Mapped[int] = mapped_column(Integer, nullable=False)
    year_of_manufacture: Mapped[int] = mapped_column(Integer, nullable=False)
    acquisition_date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    engine_hours: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 1), nullable=False, server_default=text('0'))

    assignment: Mapped[list['WorkAssignments']] = relationship('WorkAssignments', secondary='assignment_equipment', back_populates='equipment')
    model: Mapped['EquipmentModels'] = relationship('EquipmentModels', back_populates='equipment')
    status: Mapped['EquipmentStatuses'] = relationship('EquipmentStatuses', back_populates='equipment')
    fuel_records: Mapped[list['FuelRecords']] = relationship('FuelRecords', back_populates='equipment')
    maintenance_records: Mapped[list['MaintenanceRecords']] = relationship('MaintenanceRecords', back_populates='equipment')


t_assignment_equipment = Table(
    'assignment_equipment', Base.metadata,
    Column('assignment_id', Integer, primary_key=True),
    Column('equipment_id', Integer, primary_key=True),
    ForeignKeyConstraint(['assignment_id'], ['work_assignments.assignment_id'], ondelete='CASCADE', onupdate='CASCADE', name='fk_assignment_equipment_assignment'),
    ForeignKeyConstraint(['equipment_id'], ['equipment.equipment_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_assignment_equipment_equipment'),
    PrimaryKeyConstraint('assignment_id', 'equipment_id', name='pk_assignment_equipment')
)


class FuelRecords(Base):
    __tablename__ = 'fuel_records'
    __table_args__ = (
        CheckConstraint('price_per_liter >= 0::numeric', name='ck_fuel_records_price'),
        CheckConstraint('volume_liters > 0::numeric', name='ck_fuel_records_volume'),
        ForeignKeyConstraint(['employee_id'], ['employees.employee_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_fuel_records_employee'),
        ForeignKeyConstraint(['equipment_id'], ['equipment.equipment_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_fuel_records_equipment'),
        ForeignKeyConstraint(['fuel_type_id'], ['fuel_types.fuel_type_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_fuel_records_type'),
        PrimaryKeyConstraint('fuel_record_id', name='pk_fuel_records')
    )

    fuel_record_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    equipment_id: Mapped[int] = mapped_column(Integer, nullable=False)
    fuel_type_id: Mapped[int] = mapped_column(Integer, nullable=False)
    employee_id: Mapped[int] = mapped_column(Integer, nullable=False)
    fueled_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    volume_liters: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    price_per_liter: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    employee: Mapped['Employees'] = relationship('Employees', back_populates='fuel_records')
    equipment: Mapped['Equipment'] = relationship('Equipment', back_populates='fuel_records')
    fuel_type: Mapped['FuelTypes'] = relationship('FuelTypes', back_populates='fuel_records')


class MaintenanceRecords(Base):
    __tablename__ = 'maintenance_records'
    __table_args__ = (
        CheckConstraint('cost >= 0::numeric', name='ck_maintenance_records_cost'),
        CheckConstraint('engine_hours >= 0::numeric', name='ck_maintenance_records_engine_hours'),
        ForeignKeyConstraint(['employee_id'], ['employees.employee_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_maintenance_records_employee'),
        ForeignKeyConstraint(['equipment_id'], ['equipment.equipment_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_maintenance_records_equipment'),
        ForeignKeyConstraint(['maintenance_type_id'], ['maintenance_types.maintenance_type_id'], ondelete='RESTRICT', onupdate='CASCADE', name='fk_maintenance_records_type'),
        PrimaryKeyConstraint('maintenance_id', name='pk_maintenance_records')
    )

    maintenance_id: Mapped[int] = mapped_column(Integer, Identity(start=1, increment=1, minvalue=1, maxvalue=2147483647, cycle=False, cache=1), primary_key=True, autoincrement=True)
    equipment_id: Mapped[int] = mapped_column(Integer, nullable=False)
    maintenance_type_id: Mapped[int] = mapped_column(Integer, nullable=False)
    employee_id: Mapped[int] = mapped_column(Integer, nullable=False)
    performed_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    cost: Mapped[decimal.Decimal] = mapped_column(Numeric(12, 2), nullable=False, server_default=text('0'))
    engine_hours: Mapped[decimal.Decimal] = mapped_column(Numeric(10, 1), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)

    employee: Mapped['Employees'] = relationship('Employees', back_populates='maintenance_records')
    equipment: Mapped['Equipment'] = relationship('Equipment', back_populates='maintenance_records')
    maintenance_type: Mapped['MaintenanceTypes'] = relationship('MaintenanceTypes', back_populates='maintenance_records')
