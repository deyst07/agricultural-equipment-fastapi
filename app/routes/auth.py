from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.exceptions import HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse

from app.auth import (
    USERNAME_PATTERN,
    check_credentials,
    login_user,
    logout_user,
    register_user,
)
from app.database.database import DbSession
from app.dependencies import get_current_user
from app.templates import templates

router = APIRouter()

@router.get("/login", response_class=HTMLResponse)
def user_login(request: Request, error: str | None = None):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": error}
    )

@router.post("/api/login", response_class=RedirectResponse)
def login(
        db: DbSession,
        username: Annotated[str, Form()],
        password: Annotated[str, Form()],
):
    user = check_credentials(db, username, password)
    if user is None:
        return RedirectResponse("/login?error=wrong", status_code=303)

    response = RedirectResponse("/equipments", status_code=303)
    login_user(db, response, user)
    return response

@router.post("/api/logout", response_class=RedirectResponse)
def logout(
    request: Request,
    db: DbSession,
):
    response = RedirectResponse("/login", status_code=303)
    logout_user(db, response, request)
    return response

@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: DbSession):
    if get_current_user(request, db):
        return RedirectResponse("/home", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"error": None, "username": ""}
    )

@router.post("/api/register", response_class=HTMLResponse)
def register(
    request: Request,
    db: DbSession,
    username: str = Form(),
    password: str = Form(),
    password_repeat: str = Form(),
):
    username = username.strip()
    error = None
    if not USERNAME_PATTERN.fullmatch(username):
        error = "Имя от 3 до 30 символов: буквы, цифры, точка, дефис и подчёркивание"
    elif len(password) < 6:
        error = "Пароль должен быть не короче 6 символов"
    elif len(password) > 128:
        error = "Пароль не должен превышать 128 символов"
    elif password != password_repeat:
        error = "Пароли не совпадают"

    user = register_user(db, username, password) if error is None else None
    if error is None and user is None:
        error = "Это имя уже занято"
    if error:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": error, "username": username},
            status_code=400,
        )
    if user is None:
        raise HTTPException(status_code=500, detail="Не удалось создать пользователя")

    response = RedirectResponse("/home", status_code=303)
    login_user(db, response, user)

    return response
