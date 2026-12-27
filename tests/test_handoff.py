import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.database import connect
from app.main import app

STAFF = {"X-Demo-Role": "staff"}
ACME = {"X-Demo-Role": "acme"}
GPU = "/api/gpus/G-104"
FLAG = {"version": 0, "symptom": "Cooling issue"}


@pytest.fixture
def client(monkeypatch):
    if os.getenv("PGDATABASE") != "fleet_test" or os.getenv("PGHOST") != "test-db":
        raise RuntimeError("Use the disposable Compose tests service")
    with connect() as db:
        db.execute("CREATE SCHEMA handoff")
    monkeypatch.setenv("PGOPTIONS", "-c search_path=handoff")
    try:
        with TestClient(app, raise_server_exceptions=False, headers=STAFF) as session:
            yield session
    finally:
        with connect() as db:
            db.execute("DROP SCHEMA handoff CASCADE")


def test_flag(client):
    client.put(GPU + "/note", json={"internal_note": "Private fan check"})
    before = client.get(GPU).json()
    payload = dict(FLAG, request_id=str(uuid4()))
    assert client.post(GPU + "/flag", json=payload, headers=ACME).status_code == 403
    assert client.post(GPU + "/flag", json=dict(payload, symptom=" ")).status_code == 422
    assert client.post(GPU + "/flag", json=dict(payload, version=1)).status_code == 409
    assert client.get(GPU).json() == before
    assert "Flag GPU" in client.get("/?serial=G-104").text
    result = client.post(GPU + "/flag", json=payload)
    assert result.status_code == 200
    assert client.post(GPU + "/flag", json=payload).json() == result.json()
    assert client.post(GPU + "/flag", json=dict(payload, symptom="Different")).status_code == 409
    assert client.post(GPU + "/flag", json=dict(payload, version=1, request_id=str(uuid4()))).status_code == 409
    after = client.get(GPU).json()
    event, = after["events"]
    assert event["occurred_at"] == result.json()["occurred_at"]
    assert event["milestone"] == "Issue reported" and event["actor"] == "staff"
    assert after == dict(before, version=1, status="Flagged", events=[event])
    assert after["slot"] == 3 and after["customer_id"] == "acme"
    assert any(s["serial"] == "G-104" and s["slot"] == 3 for s in client.get("/api/slots").json())
    page = client.get("/?serial=G-104").text
    assert "Cooling issue" in page and "Flagged" in page and "Flag GPU" not in page
    assert "Cooling issue" not in client.get("/?serial=G-104", headers=ACME).text
    assert "events" not in client.get(GPU, headers=ACME).json()


def test_failed_event_rolls_back_flag(client):
    client.put(GPU + "/note", json={"internal_note": "Keep me"})
    before = client.get(GPU).json()
    with connect() as db:
        db.execute("ALTER TABLE gpu_events ADD CHECK (action <> 'flag')")
    assert client.post(GPU + "/flag", json=dict(FLAG, request_id=str(uuid4()))).status_code == 500
    assert client.get(GPU).json() == before


def test_failed_removal_retains_slot(client):
    client.post(GPU + "/flag", json=dict(FLAG, request_id=str(uuid4())))
    before = client.get(GPU).json()
    with connect() as db:
        db.execute("ALTER TABLE gpu_events ADD CHECK (action <> 'remove')")
    move = dict(version=1, source_slot_id=before["slot_id"], destination="Dallas warehouse", request_id=str(uuid4()))
    assert client.post(GPU + "/remove", json=move).status_code == 500
    assert client.get(GPU).json() == before
    assert before["slot"] == 3 and before["status"] == "Flagged"


def test_removal_and_dispatch(client):
    def occupant():
        return next(row["serial"] for row in client.get("/api/slots").json() if row["slot_id"] == slot_id)

    slot_id = client.get(GPU).json()["slot_id"]
    assert client.post(GPU + "/flag", json=dict(FLAG, request_id=str(uuid4()))).status_code == 200
    move = dict(version=1, source_slot_id=slot_id, destination="Dallas warehouse", request_id=str(uuid4()))
    page = client.get("/?serial=G-104").text
    assert "G-104 from Dallas T-07 slot 3 to Dallas warehouse" in page
    assert "Confirm physical removal" in page and "Confirm dispatch" not in page
    assert client.post(GPU + "/remove", json=move, headers=ACME).status_code == 403
    assert client.post(GPU + "/dispatch", json=move).status_code == 409
    assert client.post(GPU + "/remove", json=dict(move, version=0)).status_code == 409
    assert client.post(GPU + "/remove", json=dict(move, source_slot_id=slot_id + 1)).status_code == 409
    assert client.post(GPU + "/remove", json=dict(move, destination="Wrong")).status_code == 422
    assert occupant() == "G-104"
    result = client.post(GPU + "/remove", json=move)
    assert result.status_code == 200 and occupant() is None
    with TestClient(app, headers=STAFF) as restarted:
        removed = restarted.get(GPU).json()
        assert removed["slot"] is None and removed["custodian"] == "Site technician"
        assert [e["milestone"] for e in removed["events"]] == ["Issue reported", None]
        assert "Confirm dispatch" in restarted.get("/?serial=G-104").text
        assert restarted.get(GPU, headers=ACME).json()["status"] == "Removed"
        assert restarted.get(GPU, headers=ACME).json()["slot"] is None
        assert restarted.get("/api/gpus/G-106", headers=ACME).status_code == 404
    with connect() as db:
        db.execute("""INSERT INTO gpus (serial, customer_id, slot_id, status)
                      VALUES ('G-200', 'acme', %s, 'Installed')""", (slot_id,))
    assert client.post(GPU + "/remove", json=move).json() == result.json()
    assert client.post(GPU + "/remove", json=dict(move, request_id=str(uuid4()))).status_code == 409
    assert client.get(GPU).json() == removed and occupant() == "G-200"
    dispatch = dict(move, version=2, request_id=str(uuid4()))
    assert client.post(GPU + "/dispatch", json=dispatch, headers=ACME).status_code == 403
    assert client.post(GPU + "/dispatch", json=dispatch).status_code == 200
    assert client.post(GPU + "/dispatch", json=dispatch).status_code == 200
    assert client.post(GPU + "/remove", json=move).json() == result.json()
    gpu = client.get(GPU).json()
    assert gpu["customer_id"] == "acme" and gpu["status"] == "In transit"
    assert gpu["destination"] == "Dallas warehouse" and gpu["custodian"] == "Transport team"
    assert gpu["events"][:2] == removed["events"]
    assert [e["milestone"] for e in gpu["events"]] == ["Issue reported", None, "On the way to the warehouse"]
    for event in gpu["events"]:
        assert (event["site"], event["tower"], event["slot"]) == ("Dallas", "T-07", 3)
        assert event["actor"] == "staff" and event["occurred_at"]
    assert occupant() == "G-200"
