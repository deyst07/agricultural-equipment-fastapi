import math
from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import Depends, Form, HTTPException, Path, status
from fastapi.params import Query
from fastapi.requests import Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.routing import APIRouter
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.database.database import DbSession
from app.database.db_api import (
    create_equipment,
    delete_equipment,
    get_equipment_by_id,
    get_equipment_form_data,
    update_equipment,
)
from app.dependencies import get_required_user, require_role
from app.models.models import Equipment
from app.models.users import Users
from app.schemas.equipment import EquipmentData
from app.templates import templates

router = APIRouter(
    dependencies=[Depends(get_required_user)]
)

@router.get('/equipments', response_class=HTMLResponse,)
def equipments(
    db: DbSession,
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    search: Annotated[str | None, Query(max_length=50)] = None,
):
    offset = (page - 1) * limit

    count_stmt = select(func.count(Equipment.equipment_id))
    stmt = (
        select(Equipment)
        .options(
            joinedload(Equipment.model),
            joinedload(Equipment.status),
        )
        .order_by(Equipment.equipment_id)
    )

    if search:
        clean_search = search.strip()
        filter_condition = Equipment.inventory_number.ilike(f'%{clean_search}%')
        count_stmt = count_stmt.where(filter_condition)
        stmt = stmt.where(filter_condition)

    total_count = db.scalar(count_stmt) or 0
    total_pages = max(1, math.ceil(total_count / limit))

    data = db.scalars(stmt.offset(offset).limit(limit)).all()

    return templates.TemplateResponse(
        request = request,
        name = "equipments.html",
        context = {
            "user": user,
            "data": data,
            "page": page,
            "total_pages": total_pages,
            "total_count": total_count,
            "search": search or "",
        },
    )

def form_page(
    request: Request,
    db,
    user,
    action: str,
    equipment=None,
    form_data=None,
    errors=None,
    general_error=None,
    status_code=200,
):
    models, statuses = get_equipment_form_data(db)
    return templates.TemplateResponse(
        request=request,
        name="equipment_form.html",
        context={
            "user": user,
            "current_year": date.today().year,
            "models": models,
            "statuses": statuses,
            "equipment": equipment,
            "action": action,
            "form_data": form_data or {},
            "errors": errors or {},
            "general_error": general_error,
        },
        status_code=status_code,
    )


def validate_form(form_data: dict):
    try:
        return EquipmentData(**form_data), {}
    except ValidationError as error:
        errors = {
            item['loc'][0]: item['msg'].removeprefix('Value error, ')
            for item in error.errors()
        }
        return None, errors


@router.get(
    "/equipments/new",
    response_class=HTMLResponse,
    dependencies=[Depends(require_role("admin"))],
)
def equipment_new(
    db: DbSession,
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
):
    return form_page(request, db, user, action="/equipments")


@router.post(
    "/equipments",
    dependencies=[Depends(require_role("admin"))]
)
def equipment_create(
    request: Request,
    db: DbSession,
    user: Annotated[Users, Depends(get_required_user)],
    inventory_number: Annotated[str, Form()],
    model_id: Annotated[int, Form()],
    status_id: Annotated[int, Form()],
    year_of_manufacture: Annotated[int, Form()],
    acquisition_date: Annotated[date, Form()],
    engine_hours: Annotated[Decimal, Form()],
):
    form_data = {
        'inventory_number': inventory_number,
        'model_id': model_id,
        'status_id': status_id,
        'year_of_manufacture': year_of_manufacture,
        'acquisition_date': acquisition_date,
        'engine_hours': engine_hours,
    }

    data, errors = validate_form(form_data)
    if errors:
        return form_page(request, db, user, "/equipments",
                         form_data=form_data, errors=errors, status_code=422)

    try:
        create_equipment(db, data)
    except ValueError as error:
        return form_page(request, db, user, "/equipments",
                         form_data=form_data, general_error=str(error), status_code=400)

    return RedirectResponse(url="/equipments", status_code=status.HTTP_303_SEE_OTHER)


@router.get(
    "/equipments/{equipment_id}/edit",
    response_class=HTMLResponse,
    dependencies=[Depends(require_role("admin"))],
)
def equipment_edit(
    equipment_id: Annotated[int, Path(gt=0)],
    db: DbSession,
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
):
    equipment = get_equipment_by_id(db, equipment_id)

    if equipment is None:
        raise HTTPException(status_code=404, detail="Техника не найдена.")

    return form_page(request, db, user,
                     action=f"/equipments/{equipment_id}/edit", equipment=equipment)


@router.post(
    "/equipments/{equipment_id}/edit",
    dependencies=[Depends(require_role("admin"))]
)
def equipment_update(
    equipment_id: Annotated[int, Path(gt=0)],
    request: Request,
    db: DbSession,
    user: Annotated[Users, Depends(get_required_user)],
    inventory_number: Annotated[str, Form()],
    model_id: Annotated[int, Form()],
    status_id: Annotated[int, Form()],
    year_of_manufacture: Annotated[int, Form()],
    acquisition_date: Annotated[date, Form()],
    engine_hours: Annotated[Decimal, Form()],
):
    form_data = {
        'inventory_number': inventory_number,
        'model_id': model_id,
        'status_id': status_id,
        'year_of_manufacture': year_of_manufacture,
        'acquisition_date': acquisition_date,
        'engine_hours': engine_hours,
    }
    action = f"/equipments/{equipment_id}/edit"
    equipment = get_equipment_by_id(db, equipment_id)

    if equipment is None:
        raise HTTPException(status_code=404, detail="Техника не найдена.")

    data, errors = validate_form(form_data)
    if errors:
        return form_page(request, db, user, action, equipment=equipment,
                         form_data=form_data, errors=errors, status_code=422)

    try:
        update_equipment(db, equipment_id, data)
    except ValueError as error:
        return form_page(request, db, user, action, equipment=equipment,
                         form_data=form_data, general_error=str(error), status_code=400)

    return RedirectResponse(
        url=f"/equipments/{equipment_id}",
        status_code=status.HTTP_303_SEE_OTHER
    )


@router.post(
    "/equipments/{equipment_id}/delete",
    dependencies=[Depends(require_role("admin"))]
)
def equipment_delete(
    equipment_id: Annotated[int, Path(gt=0)],
    db: DbSession
):
    try:
        deleted = delete_equipment(db, equipment_id)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Техника не найдена."
        )

    return RedirectResponse(
        url="/equipments",
        status_code=status.HTTP_303_SEE_OTHER
    )

@router.get("/equipments/{equipment_id}", response_class = HTMLResponse, dependencies=[Depends(get_required_user)])
def equipment(
    db: DbSession,
    request: Request,
    equipment_id: Annotated[int, Path(gt=0)],
    user: Annotated[Users, Depends(get_required_user)],
):
    equipment = get_equipment_by_id(db, equipment_id)
    if equipment is None:
        raise HTTPException(status_code=404, detail='Техника не найдена.')

    return templates.TemplateResponse(
        request = request,
        name = "equipment.html",
        context = {
            "user": user,
            "equipment": equipment,
            "is_equipment_detail": True,
        }
    )
