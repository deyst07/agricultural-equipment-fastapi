import hashlib
import re
import secrets
from datetime import UTC, datetime, timedelta

from fastapi.responses import Response
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.models.sessions import Sessions
from app.models.users import Users

SESSION_TTL = timedelta(days=7)
USERNAME_PATTERN = re.compile(r"[\w.-]{3,30}")

def find_user(db: Session, username: str):
    return db.scalar(select(Users).where(Users.username == username))

def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(db: Session, username: str, password: str):
    if find_user(db, username):
        return None
    user = Users(username=username, password=hash_password(password))
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        return None

def check_credentials(db: Session, username: str, password: str) -> Users | None:
    user = db.scalar(select(Users).where(Users.username == username))
    if user is None:
        return None
    if user.password != hash_password(password):
        return None
    return user

def login_user(db: Session, response: Response, user: Users):
    session_id = secrets.token_hex(16)
    expires_at = datetime.now(UTC) + SESSION_TTL
    new_session = Sessions(
        session_id=session_id,
        user_id=user.id,
        expires_at=expires_at
    )
    db.add(new_session)
    db.commit()

    response.set_cookie(
        key='session_id',
        value = session_id,
        max_age=int(SESSION_TTL.total_seconds()),
        httponly=True,
    )
    return session_id

def logout_user(db: Session, response: Response, request: Request):
    session_id = request.cookies.get('session_id')
    if session_id:
        db.execute(delete(Sessions).where(Sessions.session_id == session_id))
        db.commit()
    response.delete_cookie(key='session_id')
