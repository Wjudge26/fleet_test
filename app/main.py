from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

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


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: int = Field(ge=0, strict=True)
    request_id: UUID


class Flag(Action):
    symptom: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class Move(Action):
    source_slot_id: int = Field(gt=0, strict=True)
    destination: Literal["Dallas warehouse"]


@app.get("/")
def inventory(request: Request, role: Role = "staff", serial: str | None = None, available: bool = False):
    if serial is not None:
        serial = serial.strip()
    vacancies = available and serial is None
    cards = slots(role, available=True) if vacancies else inventory_rows(role, serial)
    detail = get_gpu(cards[0]["serial"], role) if role == "staff" and serial and cards else None
    if detail:
        cards[0].update(detail)
    return templates.TemplateResponse(request, "inventory.html", {
        "detail": detail, "request_id": uuid4(),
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
                """SELECT serial, customer_id, site, tower, slot, status, internal_note, version,
                          slot_id, custodian, destination
                   FROM gpus LEFT JOIN slots USING (customer_id, slot_id)
                   WHERE serial = %s""", (serial,)
            ).fetchone()
            if gpu:
                gpu["events"] = db.execute(
                    """SELECT version, occurred_at, actor, action, symptom, source_slot_id, site,
                              tower, slot, milestone, status, destination, custodian
                       FROM gpu_events WHERE serial = %s AND version <= %s ORDER BY version""",
                    (serial, gpu["version"]),
                ).fetchall()
        else:
            gpu = db.execute(
                """SELECT serial, site, tower, slot, status FROM gpu_inventory
                   WHERE serial = %s AND customer_id = %s""",
                (serial, role),
            ).fetchone()
    if not gpu:
        raise HTTPException(404, "GPU not found")
    return gpu


@app.post("/api/gpus/{serial}/flag")
def flag(serial: str, body: Flag, role: Role):
    return change_gpu(serial, role, body, "flag", ("Installed", "In service"), "Flagged", "Issue reported")


@app.post("/api/gpus/{serial}/remove")
def remove(serial: str, body: Move, role: Role):
    return change_gpu(serial, role, body, "remove", ("Flagged",), "Removed", None)


@app.post("/api/gpus/{serial}/dispatch")
def dispatch(serial: str, body: Move, role: Role):
    return change_gpu(serial, role, body, "dispatch", ("Removed",), "In transit", "On the way to the warehouse")


def change_gpu(serial, role, body, action, allowed, status, milestone):
    if role != "staff":
        raise HTTPException(403, "Staff access required")
    with connect() as db:
        gpu = db.execute(
            """SELECT serial, status, version, slot_id, site, tower, slot, destination
               FROM gpus LEFT JOIN slots USING (customer_id, slot_id)
               WHERE serial = %s FOR UPDATE OF gpus""", (serial,)
        ).fetchone()
        if not gpu:
            raise HTTPException(404, "GPU not found")
        symptom = body.symptom if isinstance(body, Flag) else None
        destination = body.destination if isinstance(body, Move) else None
        saved = db.execute(
            """SELECT serial, version, status, occurred_at, action, symptom, source_slot_id, destination
               FROM gpu_events WHERE actor = %s AND request_id = %s""", (role, body.request_id)
        ).fetchone()
        if saved:
            if (saved["serial"] != serial or saved["version"] != body.version + 1
                    or saved["action"] != action or saved["symptom"] != symptom
                    or saved["destination"] != destination
                    or isinstance(body, Move) and saved["source_slot_id"] != body.source_slot_id):
                raise HTTPException(409, "Request ID already used")
            return {key: saved[key] for key in ("serial", "version", "status", "occurred_at")}
        if gpu["version"] != body.version or gpu["status"] not in allowed:
            raise HTTPException(409, "Check the current GPU status and version")
        if action == "dispatch":
            source = db.execute(
                """SELECT source_slot_id AS slot_id, site, tower, slot FROM gpu_events
                   WHERE serial = %s AND version = %s AND action = 'remove'""", (serial, body.version)
            ).fetchone()
            if not source or destination != gpu["destination"]:
                raise HTTPException(409, "Check the recorded removal and destination")
        else:
            source = gpu
        if isinstance(body, Move) and source["slot_id"] != body.source_slot_id:
            raise HTTPException(409, "Source slot changed. Scan the GPU again.")
        custodian = "Transport team" if action == "dispatch" else "Site technician"
        db.execute(
            """UPDATE gpus SET status = %s, version = version + 1, slot_id = %s,
                               custodian = %s, destination = %s WHERE serial = %s""",
            (status, gpu["slot_id"] if action == "flag" else None, custodian, destination, serial),
        )
        event = db.execute(
            """INSERT INTO gpu_events (serial, version, actor, request_id, action, symptom,
                                       source_slot_id, site, tower, slot, milestone, status, custodian, destination)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
               ON CONFLICT (actor, request_id) DO NOTHING RETURNING serial, version, status, occurred_at""",
            (serial, body.version + 1, role, body.request_id, action, symptom, source["slot_id"],
             source["site"], source["tower"], source["slot"], milestone, status, custodian, destination),
        ).fetchone()
        if not event:
            raise HTTPException(409, "Request ID already used")
        return event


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
