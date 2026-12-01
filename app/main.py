from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.api import get_equipment_by_id
from app.models.equipment import sample_data
from app.templates import templates

app = FastAPI()

@app.get("/", response_class = RedirectResponse)
def zero():
    response = RedirectResponse("/home", status_code = 301)
    
    return response

@app.get("/home", response_class = HTMLResponse)
def home(request: Request):
    
    return templates.TemplateResponse(
        request = request,
        name = "home.html",
        context = {},
    )

@app.get("/equipments", response_class = HTMLResponse)
def equipments(request: Request):
    data = sample_data
    
    return templates.TemplateResponse(
        request = request,
        name = "equipments.html",
        context = {"data" : data},
    )

@app.get("/equipments/{equipment_id}", response_class = HTMLResponse)
def equipment(request: Request, equipment_id: int):
    equipment = get_equipment_by_id(sample_data, equipment_id)
    
    return templates.TemplateResponse(
        request = request,
        name = "equipment.html",
        context = {
            "equipment": equipment
        }
    )
