from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, Date, Numeric, VARCHAR, ForeignKey

from database.database import Base


class Equipment(Base):
    __tablename__ = "equipment"

    equipment_id: Mapped[int] = mapped_column(Integer, primary_key = True)
    inventory_number: Mapped[str] = mapped_column(VARCHAR(50))
    model_id: Mapped[int] = mapped_column(Integer, ForeignKey("equipment_models.model_id"))
    