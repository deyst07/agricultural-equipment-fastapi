import uuid
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, Request
from fastapi.datastructures import UploadFile
from fastapi.param_functions import Depends
from fastapi.responses import HTMLResponse, JSONResponse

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


def save_upload(file: UploadFile) -> Path:
    if not file.filename or not file.filename.lower().endswith('.csv'):
        raise ValueError("Необходимо загрузить CSV-файл.")

    content = file.file.read()

    if not content:
        raise ValueError("Загруженный файл пуст.")

    if len(content) > MAX_FILE_SIZE:
        raise ValueError("Размер файла не должен превышать 5 МБ.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_path = UPLOAD_DIR / f'{uuid.uuid4().hex}.csv'
    file_path.write_bytes(content)
    return file_path


def run_import(db, file: UploadFile, etl_function):
    try:
        file_path = save_upload(file)
        result = etl_function(db, file_path)
    except ValueError as error:
        return JSONResponse(status_code=400, content={'detail': str(error)})

    return JSONResponse(
        content={
            'filename': file.filename,
            'extracted': result['extracted'],
            'loaded': result['loaded'],
            'rejected': result['rejected'],
            'errors': result['errors'],
        }
    )


@router.get('/imports', response_class=HTMLResponse)
def import_page(
    request: Request,
    user: Annotated[Users, Depends(get_required_user)],
):
    return templates.TemplateResponse(
        request=request,
        name='import.html',
        context={'user': user},
    )


@router.post('/imports/fuel-records')
def import_fuel_records(db: DbSession, file: Annotated[UploadFile, File()]):
    return run_import(db, file, run_fuel_records_etl)


@router.post('/imports/equipment')
def import_equipment(db: DbSession, file: Annotated[UploadFile, File()]):
    return run_import(db, file, run_equipment_etl)
