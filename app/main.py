from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.database.database import init_db
from app.dependencies import get_required_user
from app.models.users import Users
from app.routes.auth import router as auth_router
from app.routes.equipments import router as equipments_router
from app.templates import templates

app = FastAPI()

init_db()
app.include_router(auth_router)
app.include_router(equipments_router)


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
