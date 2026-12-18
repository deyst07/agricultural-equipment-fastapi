import math
from datetime import date, datetime, time, timedelta
from typing import Annotated

from fastapi import Depends, HTTPException, Query
from fastapi.requests import Request
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRouter
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.database.database import DbSession
from app.dependencies import get_required_user
from app.models.models import Equipment, EquipmentModels, FuelRecords
from app.models.users import Users
from app.templates import templates

router = APIRouter(
    dependencies=[Depends(get_required_user)]
)


@router.get("/fuel-records", response_class=HTMLResponse)
def fuel_records(
    db: DbSession,
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[str | None, Query(max_length=50)] = None,
    date_from: Annotated[str | None, Query()] = None,
    date_to: Annotated[str | None, Query()] = None,
    sort: Annotated[str, Query(pattern="^(newest|oldest)$")] = "newest",
):
    offset = (page - 1) * limit

    try:
        parsed_date_from = date.fromisoformat(date_from) if date_from else None
        parsed_date_to = date.fromisoformat(date_to) if date_to else None
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Некорректный формат даты."
        )

    stmt = (
        select(FuelRecords)
        .options(
            joinedload(FuelRecords.equipment)
            .joinedload(Equipment.model)
            .joinedload(EquipmentModels.manufacturer),

            joinedload(FuelRecords.employee),
            joinedload(FuelRecords.fuel_type),
        )
        .offset(offset)
        .limit(limit)
    )

    if parsed_date_from and parsed_date_to and parsed_date_from > parsed_date_to:
        raise HTTPException(
            status_code=422,
            detail="Начальная дата не может быть позже конечной."
        )

    conditions =[]

    if search and search.strip():
        clean_search = search.strip()
        conditions.append(
            FuelRecords.equipment.has(
                Equipment.inventory_number.ilike(f"%{clean_search}%")
            )
        )

    if parsed_date_from:
        conditions.append(
            FuelRecords.fueled_at >= datetime.combine(parsed_date_from, time.min)
        )

    if parsed_date_to:
        conditions.append(
            FuelRecords.fueled_at < datetime.combine(
                parsed_date_to + timedelta(days=1),
                time.min
            )
        )

    if sort == "oldest":
        stmt = stmt.order_by(FuelRecords.fueled_at.asc())
    else:
        stmt = stmt.order_by(FuelRecords.fueled_at.desc())

    count_stmt = select(func.count(FuelRecords.fuel_record_id)).where(*conditions)
    total_count = db.scalar(count_stmt) or 0

    total_pages = max(1, math.ceil(total_count / limit))

    stmt = stmt.where(*conditions)

    data = db.scalars(stmt).all()

    return templates.TemplateResponse(
        request=request,
        name='fuel_records.html',
        context={
            'user': user,
            'data': data,
            'page': page,
            'total_pages': total_pages,
            'total_count': total_count,
            'search': search or '',
            'date_from': date_from or '',
            'date_to': date_to or '',
            'sort': sort,
        }
    )
