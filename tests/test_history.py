from datetime import datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import connect
from app.main import app
from test_receiving import ACME, GPU, RECEIVE, STAFF, client, dispatch

HISTORY = GPU + "/history"
PAGE = "/gpus/G-104/history"
MESSAGES = ["Issue reported", "On the way to the warehouse", "Received at the warehouse"]


def test_customer_handoff(client):
    note = {"internal_note": "Private thermal reading 119 C"}
    assert client.put(GPU + "/note", json=note).status_code == 200
    body = dispatch(client)
    transit = client.get(HISTORY, headers=ACME).json()
    assert [event["milestone"] for event in transit["events"]] == MESSAGES[:2]
    receipt = client.post(RECEIVE, json=body)
    assert receipt.status_code == 201
    first = client.get(HISTORY, headers=ACME).json()
    assert client.post(RECEIVE, json=body).json() == receipt.json()
    duplicate = client.post(RECEIVE, json=dict(body, request_id=str(uuid4())))
    assert duplicate.status_code == 409

    with TestClient(app, headers=ACME) as restarted:
        assert restarted.get(HISTORY).json() == first
        staff = restarted.get(HISTORY, headers=STAFF).json()
        assert staff["internal_note"] == note["internal_note"]
        assert [e["action"] for e in staff["events"]] == ["flag", "remove", "dispatch", "receive"]
        assert staff["events"][0]["symptom"] == "Cooling issue"
        assert staff["events"][-1]["bench"] == "B-02"
        assert staff["customer_id"] == "acme"
        assert set(first) == {"serial", "status", "events"}
        assert first["serial"] == "G-104" and first["status"] == staff["status"]
        assert [e["milestone"] for e in first["events"]] == MESSAGES
        for event, index in zip(first["events"], (0, 2, 3)):
            assert set(event) == {"milestone", "occurred_at"}
            assert datetime.fromisoformat(event["occurred_at"]) == datetime.fromisoformat(
                staff["events"][index]["occurred_at"]
            )
        assert first["events"][:2] == transit["events"]
        staff_page = restarted.get(PAGE, headers=STAFF)
        assert staff_page.status_code == 200
        for internal in ("Cooling issue", "Work order", "B-02", staff["events"][0]["actor"]):
            assert internal in staff_page.text
        html = restarted.get(PAGE)
        assert html.status_code == 200
        assert all(html.text.count(label) == 1 for label in MESSAGES)
        assert all(event["occurred_at"][:10] in html.text for event in first["events"])
        assert html.text.index(MESSAGES[0]) < html.text.index(MESSAGES[1]) < html.text.index(MESSAGES[2])
        for response in (html, restarted.get(HISTORY), restarted.get("/?serial=G-104"), restarted.get(GPU)):
            for private in (note["internal_note"], "Cooling issue", "Site technician", "Transport team",
                            "Warehouse team", "B-02", "raw_result", "internal_note", "G-106", "Birch"):
                assert private not in response.text


def test_history_isolation_and_rejected_edits(client):
    assert client.get(HISTORY, headers=ACME).json()["events"] == []
    for path in ("/api/gpus/G-106/history", "/gpus/G-106/history"):
        assert client.get(path, headers=STAFF).status_code == 200
        miss = client.get(path, headers=ACME)
        assert miss.status_code == 404 and "Birch" not in miss.text
    inventory = client.get("/", headers=ACME).text
    assert "G-104" in inventory and "G-106" not in inventory
    assert "G-106" in client.get("/").text
    assert client.get("/receiving?serial=G-104", headers=ACME).status_code == 403
    before = client.get(GPU).json()
    for path in (HISTORY, PAGE):
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            response = client.request(method, path, json={"milestone": "Fake"}, headers=ACME)
            assert response.status_code == 403
    assert client.get(GPU).json() == before


def test_removal_only_preserves_issue_date(client):
    gpu = client.get(GPU).json()
    flag = dict(version=gpu["version"], request_id=str(uuid4()), symptom="Fan stall")
    assert client.post(GPU + "/flag", json=flag).status_code == 200
    flagged = client.get(HISTORY, headers=ACME).json()["events"]
    assert [event["milestone"] for event in flagged] == MESSAGES[:1]
    move = dict(version=1, request_id=str(uuid4()), destination="Dallas warehouse", source_slot_id=gpu["slot_id"])
    assert client.post(GPU + "/remove", json=move).status_code == 200
    assert client.get(HISTORY, headers=ACME).json()["events"] == flagged
    with connect() as db:
        assert db.execute("SELECT count(*) AS n FROM gpu_events WHERE serial = 'G-104'").fetchone()["n"] == 2
        db.execute("UPDATE gpu_events SET milestone = 'Private removal' WHERE action = 'remove'")
    assert client.get(HISTORY, headers=ACME).json()["events"] == flagged


def test_acme_navigation(client):
    page = client.get("/acme").text
    assert 'action="/acme"' in page and 'href="/gpus/G-104/history"' in page
    assert "G-106" not in page and "Receiving" not in page
    assert "G-106" not in client.get("/acme?serial=G-106").text.split('id="results"')[-1]
    assert 'href="/acme"' in client.get(PAGE, headers=ACME).text
    with TestClient(app) as browser:
        assert 'href="/acme"' in browser.get(PAGE).text
        assert browser.get("/gpus/G-106/history").status_code == 404
