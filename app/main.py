from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.database import connect, setup


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup()
    yield


app = FastAPI(title="GPU inventory", lifespan=lifespan, docs_url=None, redoc_url=None)
APP_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=APP_DIR / "templates")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
Role = Annotated[Literal["staff", "acme"], Header(alias="X-Demo-Role")]


class Note(BaseModel):
    internal_note: str = Field(max_length=500)


@app.get("/")
def inventory(request: Request, role: Role = "staff"):
    with connect() as db:
        cards = db.execute(
            """SELECT serial, customers.name AS customer, site, tower, slot, status
               FROM gpus JOIN customers ON customer_id = customers.id
               WHERE %s = 'staff' OR customer_id = %s
               ORDER BY serial""",
            (role, role),
        ).fetchall()
    return templates.TemplateResponse(request, "inventory.html", {"cards": cards, "role": role})


@app.get("/api/gpus/{serial}")
def get_gpu(serial: str, role: Role):
    with connect() as db:
        if role == "staff":
            gpu = db.execute("SELECT * FROM gpus WHERE serial = %s", (serial,)).fetchone()
        else:
            gpu = db.execute(
                """SELECT serial, site, tower, slot, status FROM gpus
                   WHERE serial = %s AND customer_id = %s""",
                (serial, role),
            ).fetchone()
    if not gpu:
        raise HTTPException(404, "GPU not found")
    return gpu


@app.put("/api/gpus/{serial}/note")
def update_note(serial: str, note: Note, role: Role):
    if role != "staff":
        raise HTTPException(403, "Staff access required")
    with connect() as db:
        gpu = db.execute(
            """UPDATE gpus SET internal_note = %s WHERE serial = %s
               RETURNING serial, internal_note""",
            (note.internal_note, serial),
        ).fetchone()
        if not gpu:
            raise HTTPException(404, "GPU not found")
        return gpu
