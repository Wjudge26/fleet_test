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
def inventory(request: Request, role: Role = "staff", serial: str | None = None, available: bool = False):
    if serial is not None:
        serial = serial.strip()
    vacancies = available and serial is None
    cards = slots(role, available=True) if vacancies else inventory_rows(role, serial)
    return templates.TemplateResponse(request, "inventory.html", {
        "cards": cards, "role": role, "serial": serial or "", "lookup": serial is not None, "vacancies": vacancies,
    })


def inventory_rows(role, serial):
    with connect() as db:
        # Prefer the exact scanned serial when a differently cased GPU also exists.
        return db.execute(
            """SELECT serial, customers.name AS customer, site, tower, slot, status
               FROM gpu_inventory JOIN customers ON customer_id = customers.id
               WHERE (%(role)s = 'staff' OR customer_id = %(role)s)
                 AND (%(serial)s::text IS NULL OR serial IN (%(serial)s, upper(%(serial)s)))
               ORDER BY (serial = %(serial)s) DESC, serial
               LIMIT %(limit)s""",
            {"role": role, "serial": serial, "limit": 1 if serial is not None else None},
        ).fetchall()


@app.get("/api/slots")
def slots(role: Role, available: bool = False):
    with connect() as db:
        return db.execute(
            """SELECT s.slot_id, s.customer_id, c.name AS customer, s.site, s.tower, s.slot, g.serial
               FROM slots s LEFT JOIN gpus g USING (customer_id, slot_id)
               JOIN customers c ON c.id = s.customer_id
               WHERE (%s = 'staff' OR s.customer_id = %s)
                 AND (NOT %s OR g.serial IS NULL)
               ORDER BY s.customer_id, s.site, s.tower, s.slot""",
            (role, role, available),
        ).fetchall()


@app.get("/api/gpus/{serial}")
def get_gpu(serial: str, role: Role):
    with connect() as db:
        if role == "staff":
            gpu = db.execute(
                """SELECT serial, customer_id, site, tower, slot, status, internal_note
                   FROM gpu_inventory WHERE serial = %s""", (serial,)
            ).fetchone()
        else:
            gpu = db.execute(
                """SELECT serial, site, tower, slot, status FROM gpu_inventory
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
