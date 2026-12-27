from typing import Literal, get_args
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.database import connect

Bench = Literal["B-01", "B-02", "B-03"]
BENCHES = get_args(Bench)


class Receive(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: int = Field(ge=0, strict=True)
    request_id: UUID
    destination: Literal["Dallas warehouse"]
    bench: Bench


def receive_gpu(serial, body, role):
    if role != "staff":
        raise HTTPException(403, "Staff access required")
    with connect() as db:
        gpu = db.execute(
            "SELECT version, status, destination FROM gpus WHERE serial = %s FOR UPDATE", (serial,)
        ).fetchone()
        if not gpu:
            raise HTTPException(404, "GPU not found")

        # A lost response can be retried after custody and version have changed.
        saved = db.execute(
            """SELECT serial, version, status, occurred_at, order_id, bench, destination
               FROM gpu_events LEFT JOIN work_orders USING (serial, version)
               WHERE actor = %s AND request_id = %s""", (role, body.request_id)
        ).fetchone()
        if saved:
            destination = saved.pop("destination")
            if (saved["serial"] != serial or saved["version"] != body.version + 1
                    or saved["bench"] != body.bench or destination != body.destination):
                raise HTTPException(409, "Request ID already used")
            return saved

        if gpu["status"] != "In transit" or gpu["version"] != body.version:
            raise HTTPException(409, "Check the current GPU status and version")
        if gpu["destination"] != body.destination:
            raise HTTPException(409, "Shipment destination does not match this warehouse")
        db.execute(
            """UPDATE gpus SET status = 'Received', custodian = 'Warehouse team', version = version + 1
               WHERE serial = %s""", (serial,)
        )
        receipt = db.execute(
            """INSERT INTO gpu_events (serial, version, actor, request_id, action, source_slot_id,
                                       site, tower, slot, milestone, status, custodian, destination)
               SELECT serial, version + 1, %s, %s, 'receive', source_slot_id, site, tower, slot,
                      'Received at the warehouse', 'Received', 'Warehouse team', destination
               FROM gpu_events WHERE serial = %s AND version = %s AND action = 'dispatch' AND destination = %s
               ON CONFLICT (actor, request_id) DO NOTHING RETURNING serial, version, status, occurred_at""",
            (role, body.request_id, serial, body.version, body.destination),
        ).fetchone()
        if not receipt:
            raise HTTPException(409, "Check the dispatch record and request ID")
        order = db.execute(
            """INSERT INTO work_orders (serial, version, bench) VALUES (%s, %s, %s)
               ON CONFLICT (serial) WHERE closed_at IS NULL DO NOTHING RETURNING order_id, bench""",
            (serial, receipt["version"], body.bench),
        ).fetchone()
        if not order:
            raise HTTPException(409, "This GPU already has an open work order")
        return {**receipt, **order}
