import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, Request
from fastapi.datastructures import UploadFile
from fastapi.exceptions import HTTPException
from fastapi.param_functions import Depends
from fastapi.responses import HTMLResponse

from app.database.database import DbSession
from app.dependencies import get_required_user, require_role
from app.etl.importer import run_equipment_etl, run_fuel_records_etl
from app.models.users import Users
from app.templates import templates

router = APIRouter(
    dependencies=[Depends(require_role('admin'))]
)

UPLOAD_DIR = Path(__file__).resolve().parents[1] / 'data' / 'uploads'
MAX_FILE_SIZE = 5 * 1024 * 1024


@router.get('/imports', response_class=HTMLResponse)
def import_page(
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
):
    return templates.TemplateResponse(
        request=request,
        name='import.html',
        context={
            'user': user,
        }
    )

@router.post('/imports/fuel-records', response_class=HTMLResponse)
def import_fuel_records(
    request: Request,
    db: DbSession,
    user: Annotated[Users, Depends(get_required_user)],
    file: Annotated[UploadFile, File()],
):
    if not file.filename or not file.filename.lower().endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Необходимо загрузить CSV-файл"
        )

    content = file.file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Загруженный файл пуст.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="Размер файла не должен превышать 5 мб.",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    file_path = UPLOAD_DIR / f'{uuid.uuid4().hex}.csv'
    file_path.write_bytes(content)

    try:
        result = run_fuel_records_etl(db, file_path)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return templates.TemplateResponse(
        request=request,
        name='import.html',
        context={
            'user': user,
            'result_fuel': result,
            'filename_fuel': file.filename,
        }
    )

@router.post('/imports/equipment', response_class=HTMLResponse)
def import_equipment(
    request: Request,
    db: DbSession,
    user: Annotated[Users, Depends(get_required_user)],
    file: Annotated[UploadFile, File()],
):
    if not file.filename or not file.filename.lower().endswith('.csv'):
        raise HTTPException(
            status_code=400,
            detail="Необходимо загрузить CSV-файл"
        )

    content = file.file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Загруженный файл пуст.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="Размер файла не должен превышать 5 мб.",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    file_path = UPLOAD_DIR / f'{uuid.uuid4().hex}.csv'
    file_path.write_bytes(content)

    try:
        result = run_equipment_etl(db, file_path)
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return templates.TemplateResponse(
        request=request,
        name='import.html',
        context={
            'user': user,
            'result_equipment': result,
            'filename_equipment': file.filename,
        }
    )
