import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.database import connect
from app.main import app

STAFF = {"X-Demo-Role": "staff"}
ACME = {"X-Demo-Role": "acme"}
GPU = "/api/gpus/G-104"
RECEIVE = GPU + "/receive"


@pytest.fixture
def client(monkeypatch):
    if os.getenv("PGDATABASE") != "fleet_test" or os.getenv("PGHOST") != "test-db":
        raise RuntimeError("Use the disposable Compose tests service")
    with connect() as db:
        db.execute("CREATE SCHEMA receiving")
    monkeypatch.setenv("PGOPTIONS", "-c search_path=receiving")
    try:
        with TestClient(app, raise_server_exceptions=False, headers=STAFF) as session:
            yield session
    finally:
        with connect() as db:
            db.execute("DROP SCHEMA receiving CASCADE")


def dispatch(client):
    gpu = client.get(GPU).json()
    flag = dict(version=gpu["version"], request_id=str(uuid4()), symptom="Cooling issue")
    assert client.post(GPU + "/flag", json=flag).status_code == 200
    move = dict(source_slot_id=gpu["slot_id"], destination="Dallas warehouse")
    for version, action in enumerate(("remove", "dispatch"), 1):
        result = client.post(GPU + "/" + action, json=dict(move, version=version, request_id=str(uuid4())))
        assert result.status_code == 200
    assert result.json()["version"] == 3
    return dict(version=result.json()["version"], destination=move["destination"], bench="B-02", request_id=str(uuid4()))


def counts():
    with connect() as db:
        return db.execute(
            """SELECT (SELECT count(*) FROM work_orders WHERE closed_at IS NULL) AS orders,
                      (SELECT count(*) FROM gpu_events WHERE action = 'receive') AS receipts"""
        ).fetchone()


def test_receive_retry(client):
    body = dispatch(client)
    before = client.get(GPU).json()
    first = client.post(RECEIVE, json=body)
    assert first.status_code == 201
    saved = first.json()
    assert saved["order_id"] and saved["version"] == 4 and saved["bench"] == "B-02"
    with TestClient(app, headers=STAFF) as restarted:
        replay = restarted.post(RECEIVE, json=body)
        assert replay.status_code == 201 and replay.json() == saved
        assert restarted.post(RECEIVE, json=dict(body, request_id=str(uuid4()))).status_code == 409
        assert restarted.post(RECEIVE, json=dict(body, bench="B-01")).status_code == 409
        assert restarted.post(RECEIVE, json=body, headers=ACME).status_code == 403
        gpu = restarted.get(GPU).json()
    assert gpu["customer_id"] == before["customer_id"] == "acme"
    assert gpu["slot_id"] is None and gpu["custodian"] == "Warehouse team"
    assert gpu["events"][:-1] == before["events"]
    event = gpu["events"][-1]
    assert event["order_id"] == saved["order_id"] and event["bench"] == "B-02"
    assert event["occurred_at"] == saved["occurred_at"]
    assert event["milestone"] == "Received at the warehouse"
    assert counts() == {"orders": 1, "receipts": 1}


def test_scan_before_and_after_receipt(client):
    page = "/receiving?serial=G-104"
    assert client.get(page, headers=ACME).status_code == 403
    for url in (page, "/receiving?serial=unknown", "/receiving?serial="):
        miss = client.get(url)
        assert 'role="alert"' in miss.text and 'id="bench"' not in miss.text
    payload = dispatch(client)
    match = client.get("/receiving?serial=%20g-104%20")
    assert match.status_code == 200
    assert all(value in match.text for value in (
        "Acme", "Dallas", "T-07", "Slot 3", "Dallas warehouse", 'data-version="3"', "B-02", "Receive GPU",
    ))
    assert client.get(GPU).json()["status"] == "In transit"
    receipt = client.post(RECEIVE, json=payload).json()
    saved = client.get(page).text
    assert f'Work order #{receipt["order_id"]}' in saved and "B-02" in saved
    assert 'id="bench"' not in saved and "Receive GPU" not in saved


def test_invalid_arrival(client):
    body = dispatch(client)
    before = client.get(GPU).json()
    assert client.post("/api/gpus/unknown/receive", json=body).status_code == 404
    assert client.post(RECEIVE, json=body, headers=ACME).status_code == 403
    assert client.post(RECEIVE, json=dict(body, version=2)).status_code == 409
    assert client.post(RECEIVE, json=dict(body, destination="Wrong")).status_code == 422
    assert client.post(RECEIVE, json=dict(body, bench="B-99")).status_code == 422
    body.pop("bench")
    assert client.post(RECEIVE, json=body).status_code == 422
    assert client.get(GPU).json() == before
    with connect() as db:
        db.execute("UPDATE gpus SET destination = 'Other warehouse' WHERE serial = 'G-104'")
    assert client.post(RECEIVE, json=dict(body, bench="B-02")).status_code == 409
    assert client.get(GPU).json() == dict(before, destination="Other warehouse")
    with connect() as db:
        db.execute("UPDATE gpus SET destination = 'Dallas warehouse' WHERE serial = 'G-104'")
        db.execute("UPDATE gpu_events SET destination = 'Other warehouse' WHERE action = 'dispatch'")
    wrong_dispatch = client.get(GPU).json()
    assert client.post(RECEIVE, json=dict(body, bench="B-02")).status_code == 409
    assert client.get(GPU).json() == wrong_dispatch
    assert counts() == {"orders": 0, "receipts": 0}


def test_failed_order_rolls_back_custody_and_event(client):
    body = dispatch(client)
    before = client.get(GPU).json()
    with connect() as db:
        db.execute("ALTER TABLE work_orders ADD CHECK (bench <> 'B-02')")
    assert client.post(RECEIVE, json=body).status_code == 500
    assert client.get(GPU).json() == before
    assert counts() == {"orders": 0, "receipts": 0}


def test_concurrent_scans(client):
    body = dispatch(client)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda payload: client.post(RECEIVE, json=payload),
                                [body, dict(body, request_id=str(uuid4()))]))
    assert sorted(r.status_code for r in results) == [201, 409]
    assert counts() == {"orders": 1, "receipts": 1}
