from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.staticfiles import StaticFiles

from app.database.database import init_db
from app.dependencies import get_required_user
from app.models.users import Users
from app.routes.auth import router as auth_router
from app.routes.equipments import router as equipments_router
from app.routes.fuel_records import router as fuel_records_router
from app.routes.imports import router as imports_router
from app.templates import templates

app = FastAPI()

init_db()
app.mount('/static', StaticFiles(directory='app/static'), name='static')
app.include_router(auth_router)
app.include_router(equipments_router)
app.include_router(fuel_records_router)
app.include_router(imports_router)


@app.get("/", response_class = RedirectResponse)
def zero():
    response = RedirectResponse("/home", status_code = 301)
    return response

@app.get("/home", response_class = HTMLResponse)
def home(
    request: Request,
    user: Annotated[Users, Depends(get_required_user)]
):

    return templates.TemplateResponse(
        request = request,
        name = "home.html",
        context = {
            "user": user,
        },
    )

@app.exception_handler(StarletteHTTPException)
def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return templates.TemplateResponse(
        request=request,
        name='error.html',
        context={
            'status_code': exc.status_code,
            'detail': exc.detail,
        },
        status_code=exc.status_code,
    )

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    return templates.TemplateResponse(
        request=request,
        name='error.html',
        context={
            'status_code': 422,
            'detail': "Переданы некорректные данные.",
        },
        status_code=422,
    )

@app.exception_handler(Exception)
def general_exception_handler(request: Request, exc: Exception):
    return templates.TemplateResponse(
        request=request,
        name='error.html',
        context={
            'status_code': 500,
            'detail': 'Внутренная ошибка сервера.',
        },
        status_code=500,
    )
