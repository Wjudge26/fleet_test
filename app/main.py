from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.database import connect, setup
from app.receiving import BENCHES, Receive, receive_gpu
from app.release import record_release


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup()
    yield


app = FastAPI(title="GPU inventory", lifespan=lifespan, docs_url=None, redoc_url=None)
APP_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=APP_DIR / "templates")
app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
Role = Annotated[Literal["staff", "acme"], Header(alias="X-Demo-Role")]


def utc_date(value):
    if isinstance(value, str):
        value = datetime.fromisoformat(value)
    return value.astimezone(timezone.utc).strftime("%d %b %Y, %H:%M:%S UTC")


templates.env.filters["utc_date"] = utc_date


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


@app.get("/acme")
def acme_inventory(request: Request, serial: str | None = None, available: bool = False):
    return inventory(request, "acme", serial, available)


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
                              tower, slot, milestone, status, destination, custodian, bench,
                              COALESCE(w.order_id, s.order_id) AS order_id,
                              s.summary, s.approved_by, s.approved_at, s.attempt
                       FROM gpu_events LEFT JOIN work_orders w USING (serial, version)
                       LEFT JOIN return_shipments s USING (serial, version)
                       WHERE serial = %s AND version <= %s ORDER BY version""",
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


@app.get("/api/gpus/{serial}/history")
def history(serial: str, role: Role):
    if role == "staff":
        return get_gpu(serial, role)
    with connect() as db:
        # Scope the GPU and project only approved customer updates.
        gpu = db.execute(
            """SELECT g.serial, g.status,
                      COALESCE(json_agg(jsonb_build_object(
                          'milestone', e.milestone, 'occurred_at', e.occurred_at
                      ) || CASE WHEN s.summary IS NULL THEN '{}'::jsonb
                                ELSE jsonb_build_object('summary', s.summary) END
                      ORDER BY e.version) FILTER (WHERE e.milestone IS NOT NULL), '[]') AS events
               FROM gpus g LEFT JOIN gpu_events e
                 ON e.serial = g.serial AND e.action IN ('flag', 'dispatch', 'receive', 'release')
               LEFT JOIN return_shipments s ON (s.serial, s.version) = (e.serial, e.version)
               WHERE g.serial = %s AND g.customer_id = %s
               GROUP BY g.serial""", (serial, role)
        ).fetchone()
    if not gpu:
        raise HTTPException(404, "GPU not found")
    return gpu


@app.get("/gpus/{serial}/history")
def history_page(request: Request, serial: str, role: Role = "acme"):
    return templates.TemplateResponse(request, "history.html", {"gpu": history(serial, role), "role": role})


@app.api_route("/api/gpus/{serial}/history", methods=["POST", "PUT", "PATCH", "DELETE"], include_in_schema=False)
@app.api_route("/gpus/{serial}/history", methods=["POST", "PUT", "PATCH", "DELETE"], include_in_schema=False)
def reject_history_edit(serial: str):
    raise HTTPException(403, "GPU history is read-only")


@app.get("/receiving")
def receiving(request: Request, role: Role = "staff", serial: str | None = None):
    if role != "staff":
        raise HTTPException(403, "Staff access required")
    scan = serial.strip() if serial else ""
    matches = inventory_rows(role, scan) if scan else []
    gpu = get_gpu(matches[0]["serial"], role) if matches else None
    error = None
    if gpu:
        gpu["customer"] = matches[0]["customer"]
        if gpu["status"] == "In transit":
            dispatch = gpu["events"][-1] if gpu["events"] else None
            if (gpu["destination"] != "Dallas warehouse" or not dispatch
                    or dispatch["action"] != "dispatch" or dispatch["destination"] != gpu["destination"]):
                error = "Shipment mismatch. Check the dispatch record and destination."
        elif gpu["status"] != "Received":
            error = "This GPU has no shipment in transit. Check the serial."
    elif serial is not None:
        error = "GPU not found. Check the serial and try again." if scan else "Enter a GPU serial."
    return templates.TemplateResponse(request, "receiving.html", {
        "serial": scan, "gpu": gpu, "error": error, "benches": BENCHES, "request_id": uuid4(),
    })


@app.post("/api/gpus/{serial}/receive", status_code=201)
def receive(serial: str, body: Receive, role: Role):
    return receive_gpu(serial, body, role)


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


class Repair(Action):
    diagnosis: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
    work_done: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]


class CoolingTest(Action):
    temperature_c: float = Field(strict=True, allow_inf_nan=False)


COOLING_SUMMARY = "Cooling test passed."


class Release(Action):
    summary: Literal[COOLING_SUMMARY]


@app.post("/api/work-orders/{order_id}/approve")
def approve(order_id: int, body: Release, role: str = Header("", alias="X-Demo-Role")):
    return record_release(order_id, body, role, "approve")


@app.post("/api/work-orders/{order_id}/release")
def release(order_id: int, body: Release, role: str = Header("", alias="X-Demo-Role")):
    return record_release(order_id, body, role, "release")


@app.get("/work-orders")
def work_queue(request: Request, role: Role = "staff"):
    if role != "staff":
        raise HTTPException(403, "Staff access required")
    with connect() as db:
        orders = db.execute(
            """SELECT order_id, serial, bench, occurred_at,
                      (SELECT diagnosis FROM repairs WHERE repairs.order_id = w.order_id
                       ORDER BY revision DESC LIMIT 1) AS diagnosis
               FROM work_orders w JOIN gpu_events USING (serial, version)
               JOIN gpus g USING (serial)
               WHERE closed_at IS NULL AND g.status = 'Received'
               ORDER BY occurred_at, order_id"""
        ).fetchall()
    return templates.TemplateResponse(request, "work_order.html", {"orders": orders, "role": role})


def order_history(db, order_id):
    return db.execute(
        """SELECT * FROM work_order_history WHERE order_id = %s
           ORDER BY revision, attempt NULLS FIRST""", (order_id,)
    ).fetchall()


@app.get("/api/work-orders/{order_id}")
def work_order(order_id: int, role: Role):
    if role != "staff":
        raise HTTPException(403, "Staff access required")
    with connect() as db:
        order = db.execute(
            """SELECT w.order_id, w.serial, w.bench, w.closed_at, g.status, e.symptom,
                      c.name AS customer, g.custodian, g.destination,
                      r.occurred_at AS received_at
               FROM work_orders w JOIN gpus g ON g.serial = w.serial
               JOIN customers c ON c.id = g.customer_id
               JOIN gpu_events r ON (r.serial, r.version) = (w.serial, w.version)
               JOIN gpu_events e ON e.serial = w.serial AND e.version = (
                   SELECT max(version) FROM gpu_events
                   WHERE serial = w.serial AND version < w.version AND action = 'flag')
               WHERE w.order_id = %s""", (order_id,)
        ).fetchone()
        if not order:
            raise HTTPException(404, "Work order not found")
        entries = order_history(db, order_id)
        order["approval"] = db.execute(
            """SELECT attempt, summary, approved_by, approved_at, release_version
               FROM release_approvals WHERE order_id = %s AND version = %s""",
            (order_id, len(entries)),
        ).fetchone()
    order["entries"] = entries
    order["diagnosis"] = next((e["diagnosis"] for e in reversed(entries) if e["diagnosis"]), None)
    order["version"] = len(entries)
    order["revision"] = entries[-1]["revision"] if entries else 0
    return order


@app.get("/work-orders/{order_id}")
def work_order_page(request: Request, order_id: int, role: Role = "staff", qa: bool = False):
    return templates.TemplateResponse(request, "work_order.html", {
        "role": role, "order": work_order(order_id, role), "test_id": uuid4(), "repair_id": uuid4(),
        "release_id": uuid4(), "summary": COOLING_SUMMARY, "qa": qa,
    })


@app.post("/api/work-orders/{order_id}/entries", status_code=201)
def record_entry(order_id: int, body: CoolingTest | Repair, role: Role):
    if role != "staff":
        raise HTTPException(403, "Staff access required")
    with connect() as db:
        order = db.execute(
            """SELECT closed_at, status FROM work_orders JOIN gpus USING (serial)
               WHERE order_id = %s FOR UPDATE OF gpus, work_orders""", (order_id,)
        ).fetchone()
        if not order:
            raise HTTPException(404, "Work order not found")
        if order["closed_at"] or order["status"] != "Received":
            raise HTTPException(409, "This order is no longer at the repair bench.")

        # Read the log after acquiring the lock so a stale test cannot attach to a new repair.
        entries = order_history(db, order_id)
        if body.version < len(entries):
            saved = entries[body.version]
            if all(saved[key] == value for key, value in body.model_dump(exclude={"version"}).items()):
                return saved
        if body.version != len(entries):
            raise HTTPException(409, "The order changed. Refresh before recording more work.")
        if any(entry["request_id"] == body.request_id for entry in entries):
            raise HTTPException(409, "Request ID already used")

        revision = entries[-1]["revision"] if entries else 0
        if isinstance(body, Repair):
            entry = db.execute(
                """INSERT INTO repairs (order_id, revision, diagnosis, work_done, technician, request_id)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON CONFLICT (request_id) DO NOTHING""",
                (order_id, revision + 1, body.diagnosis, body.work_done, role, body.request_id),
            )
        else:
            # Each repair contributes one entry. The remaining entries are tests.
            attempt = len(entries) - revision + 1
            entry = db.execute(
                """INSERT INTO test_runs (order_id, attempt, revision, temperature_c, technician, request_id)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON CONFLICT (request_id) DO NOTHING""",
                (order_id, attempt, revision, body.temperature_c, role, body.request_id),
            )
        if not entry.rowcount:
            raise HTTPException(409, "Request ID already used")
        return order_history(db, order_id)[-1]
