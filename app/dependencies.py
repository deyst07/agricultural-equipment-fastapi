from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends, status
from fastapi.exceptions import HTTPException
from fastapi.requests import Request
from sqlalchemy import select

from app.database.database import DbSession
from app.models.sessions import Sessions
from app.models.users import Users


def get_current_user(request: Request, db: DbSession):
    session_id = request.cookies.get('session_id')
    if not session_id:
        return None
    session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
    if not session:
        return None
    if session.expires_at <= datetime.now(UTC):
        db.delete(session)
        db.commit()
        return None
    return session.user

def get_required_user(
    current_user: Annotated[Users | None, Depends(get_current_user)]
):
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Необходимо авторизоваться."
        )

    return current_user

def require_role(*allowed_roles: str):
    def role_checker(
        current_user: Annotated[Users, Depends(get_required_user)]
    ):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для выполнения операции."
            )

        return current_user

    return role_checker
