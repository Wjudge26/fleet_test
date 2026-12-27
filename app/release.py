from fastapi import HTTPException

from app.database import connect


def record_release(order_id, body, role, action):
    if role != "qa_lead":
        raise HTTPException(403, "Warehouse QA lead required")
    with connect() as db:
        gpu = db.execute(
            """SELECT g.serial, g.version, g.status, c.name AS destination
               FROM work_orders w JOIN gpus g USING (serial) JOIN customers c ON c.id = g.customer_id
               WHERE w.order_id = %s FOR UPDATE OF g""", (order_id,)
        ).fetchone()
        if not gpu:
            raise HTTPException(404, "Work order not found")
        order = db.execute(
            "SELECT version, closed_at FROM work_orders WHERE order_id = %s FOR UPDATE", (order_id,)
        ).fetchone()
        if not order:
            raise HTTPException(404, "Work order not found")

        serial = gpu["serial"]
        approval = db.execute(
            """SELECT order_id, attempt, summary, approved_by, approved_at, request_id, release_version
               FROM release_approvals WHERE order_id = %s AND version = %s""",
            (order_id, body.version),
        ).fetchone()
        # A retry after dispatch uses the stored event even if the GPU has since moved.
        if approval:
            approval_id = approval.pop("request_id")
            released = approval.pop("release_version")
            approval["serial"] = serial
            if approval["summary"] != body.summary:
                raise HTTPException(409, "Summary differs from the approved text")
            if action == "approve":
                if approval_id != body.request_id:
                    raise HTTPException(409, "This result already has an approval")
                return approval
            if released:
                saved = db.execute(
                    """SELECT version, occurred_at, status, custodian, destination FROM gpu_events
                       WHERE serial = %s AND version = %s AND actor = %s AND request_id = %s
                         AND action = 'release'""",
                    (serial, released, role, body.request_id),
                ).fetchone()
                if not saved:
                    raise HTTPException(409, "This order has already shipped")
                return {**approval, **saved}

        if order["closed_at"] or gpu["status"] != "Received" or gpu["version"] != order["version"]:
            raise HTTPException(409, "Check the open order and warehouse receipt")
        # A repair without a retest sorts last and has no passing result.
        latest = db.execute(
            """SELECT attempt, passed, count(*) OVER () AS version
               FROM work_order_history WHERE order_id = %s
               ORDER BY revision DESC, attempt DESC NULLS LAST LIMIT 1""", (order_id,)
        ).fetchone()
        if not latest or not latest["passed"]:
            raise HTTPException(409, "The latest cooling test on the current repair must pass.")
        if body.version != latest["version"]:
            raise HTTPException(409, "The order changed. Refresh before approving or shipping.")

        reserved = db.execute(
            "INSERT INTO release_requests VALUES (%s) ON CONFLICT DO NOTHING", (body.request_id,)
        )
        if not reserved.rowcount:
            raise HTTPException(409, "Request ID already used")

        if action == "approve":
            saved = db.execute(
                """INSERT INTO release_approvals (order_id, attempt, summary, approved_by, request_id, version)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   RETURNING order_id, attempt, summary, approved_by, approved_at""",
                (order_id, latest["attempt"], body.summary, role, body.request_id, body.version),
            ).fetchone()
            return {**saved, "serial": serial}

        if not approval or approval["attempt"] != latest["attempt"]:
            raise HTTPException(409, "Approve the current result and customer summary first.")
        db.execute(
            """UPDATE gpus SET status = 'Returning', custodian = 'Transport team',
                               destination = %s, version = version + 1 WHERE serial = %s""",
            (gpu["destination"], serial),
        )
        event = db.execute(
            """INSERT INTO gpu_events (serial, version, actor, request_id, action, source_slot_id,
                                       site, tower, slot, milestone, status, custodian, destination)
               SELECT serial, version + 1, %s, %s, 'release', source_slot_id, site, tower, slot,
                      'On the way back to the customer', 'Returning', 'Transport team', %s
               FROM gpu_events WHERE serial = %s AND version = %s AND action = 'receive'
               ON CONFLICT (actor, request_id) DO NOTHING
               RETURNING version, occurred_at, status, custodian, destination""",
            (role, body.request_id, gpu["destination"], serial, order["version"]),
        ).fetchone()
        if not event:
            raise HTTPException(409, "Check the receipt and request ID")
        db.execute(
            "UPDATE release_approvals SET release_version = %s WHERE order_id = %s AND attempt = %s",
            (event["version"], order_id, latest["attempt"]),
        )
        return {**approval, **event}
