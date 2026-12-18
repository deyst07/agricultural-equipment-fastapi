import os
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from fastapi.param_functions import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm.session import Session

from app.models.models import Base

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("Отсутствует DATABASE_URL. Создайте .env по примеру.")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    tables = [
        table
        for table in Base.metadata.sorted_tables
        if table.name != "v_equipment_maintenance_history"
    ]
    Base.metadata.create_all(bind=engine, tables=tables)


DbSession = Annotated[Session, Depends(get_db)]
