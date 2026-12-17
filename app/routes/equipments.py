import math
from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import Depends, Form, HTTPException, status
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
    search: Annotated[str | None, Query()] = None,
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

@router.get("/equipments/new", response_class=HTMLResponse)
def equipment_new(
    db: DbSession,
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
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
            "equipment": None,
            "action": "/equipments",
            'form_data': {},
            'errors': {},
        }
    )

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

    try:
        data = EquipmentData(**form_data)
    except ValidationError as error:
        errors = {}

        for item in error.errors():
            field = item['loc'][0]
            errors[field] = item['msg']

        models, statuses = get_equipment_form_data(db)

        return templates.TemplateResponse(
            request=request,
            name='equipment_form.html',
            context={
                'user': user,
                'equipment': None,
                'models': models,
                'statuses':statuses,
                'current_year': date.today().year,
                'action': '/equipments',
                'form_data': form_data,
                'errors': errors,
            },
            status_code=422,
        )

    try:
        create_equipment(db, data)
    except ValueError as error:
        models, statuses = get_equipment_form_data(db)

        return templates.TemplateResponse(
            request=request,
            name='equipment_form.html',
            context={
                'user': user,
                'equipment': None,
                'models': models,
                'statuses':statuses,
                'current_year': date.today().year,
                'action': '/equipments',
                'form_data': form_data,
                'errors': {},
                'general_error': str(error),
            },
            status_code=400,
        )


    return RedirectResponse(
        url="/equipments",
        status_code=status.HTTP_303_SEE_OTHER
    )

@router.get(
    "/equipments/{equipment_id}/edit",
    response_class=HTMLResponse
)
def equipment_edit(
    equipment_id: int,
    db: DbSession,
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
):
    equipment = get_equipment_by_id(db, equipment_id)

    if equipment is None:
        raise HTTPException(
            status_code=404,
            detail="Техника не найдена."
        )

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
            "action": f"/equipments/{equipment_id}/edit",
            'form_data': {},
            'errors': {},
        }
    )

@router.post(
    "/equipments/{equipment_id}/edit",
    dependencies=[Depends(require_role("admin"))]
)
async def equipment_update(
    equipment_id: int,
    request: Request,
    db: DbSession
):
    form = await request.form()

    try:
        data = EquipmentData.model_validate(dict(form))
    except ValidationError as error:
        raise HTTPException(
            status_code=422,
            detail=error.errors()
        )

    try:
        equipment = update_equipment(db, equipment_id, data)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if equipment is None:
        raise HTTPException(
            status_code=404,
            detail="Техника не найдена."
        )

    return RedirectResponse(
        url=f"/equipments/{equipment_id}",
        status_code=status.HTTP_303_SEE_OTHER
    )

@router.post(
    "/equipments/{equipment_id}/delete",
    dependencies=[Depends(require_role("admin"))]
)
def equipment_delete(
    equipment_id: int,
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
    equipment_id: int,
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
