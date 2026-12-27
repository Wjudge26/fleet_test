from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from fastapi.testclient import TestClient

from app.database import connect
from app.main import app
from test_receiving import ACME, GPU, RECEIVE, STAFF, client, dispatch


def receive_order(client):
    receipt = client.post(RECEIVE, json=dispatch(client))
    assert receipt.status_code == 201
    return f"/api/work-orders/{receipt.json()['order_id']}"


def test_repair_and_cooling_history(client):
    assert "No GPUs" in client.get("/work-orders").text
    order = receive_order(client)
    page = order.removeprefix("/api")
    assert page in client.get("/work-orders").text
    assert page in client.get("/receiving?serial=G-104").text
    detail = client.get(page).text
    assert "B-02" in detail and "Cooling issue" in detail
    public = [GPU, GPU + "/history", "/gpus/G-104/history", "/acme?serial=G-104"]
    before = [client.get(path, headers=ACME).text for path in public]

    def record(version, **fields):
        body = dict(version=version, request_id=str(uuid4()), **fields)
        response = client.post(order + "/entries", json=body)
        assert response.status_code == 201, response.text
        assert client.post(order + "/entries", json=body).json() == response.json()
        assert [client.get(path, headers=ACME).text for path in public] == before
        return response.json()

    first = record(0, temperature_c=85)
    assert first["passed"] is False and first["revision"] == 0
    assert "Cooling test failed" in client.get(page).text
    repair = record(1, diagnosis="Bearing seized", work_done="Replaced fan")
    assert repair["revision"] == 1 and "Bearing seized" in client.get("/work-orders").text
    second = record(2, temperature_c=80)
    assert second["passed"] is True and second["revision"] == 1
    with TestClient(app, headers=STAFF) as restarted:
        saved = restarted.get(order).json()
        assert saved["entries"] == [first, repair, second]
        assert saved["closed_at"] is None and saved["diagnosis"] == "Bearing seized"
        assert [first["attempt"], second["attempt"]] == [1, 2]
        assert first["test_type"] == "cooling" and first["occurred_at"] <= second["occurred_at"]
        assert all(e["technician"] == "staff" for e in saved["entries"])
        html = restarted.get(page).text
        assert html.index("Cooling test #1") < html.index("Replaced fan") < html.index("Cooling test #2")
    record(3, diagnosis="Loose lead", work_done="Connected fan")
    assert "Cooling test required for revision 2" in client.get(page).text
    assert record(4, temperature_c=80.1)["passed"] is False
    assert record(5, temperature_c=75)["passed"] is True


def test_protect_order(client):
    order = receive_order(client)
    url = order + "/entries"
    body = dict(version=0, request_id=str(uuid4()), temperature_c=80)
    for path in ("/work-orders", order, order.removeprefix("/api")):
        assert client.get(path, headers=ACME).status_code == 403
    assert client.post(url, headers=ACME, json=body).status_code == 403
    assert client.post(url, headers=ACME, json=dict(
        version=0, request_id=str(uuid4()), diagnosis="Broken fan", work_done="Replaced fan",
    )).status_code == 403
    for invalid in ({"passed": True}, {"temperature_c": True}, {"temperature_c": "85"}):
        assert client.post(url, json=dict(body, **invalid)).status_code == 422
    with connect() as db:
        db.execute("UPDATE work_orders SET closed_at = now() WHERE serial = 'G-104'")
    assert client.post(url, json=body).status_code == 409
    assert client.get(order).json()["entries"] == []
    assert "G-104" not in client.get("/work-orders").text


def test_two_technicians_submit_same_version(client):
    order = receive_order(client)
    url = order + "/entries"
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda temp: client.post(url, json={
            "version": 0, "request_id": str(uuid4()), "temperature_c": temp,
        }), (80, 85)))
    assert sorted(r.status_code for r in responses) == [201, 409]
    winner = next(r.json() for r in responses if r.status_code == 201)
    changed = dict(request_id=winner["request_id"], temperature_c=78)
    for version in (0, 1):
        assert client.post(url, json=dict(changed, version=version)).status_code == 409
    reused = dict(version=1, request_id=winner["request_id"], diagnosis="Broken fan", work_done="Replaced fan")
    assert client.post(url, json=reused).status_code == 409
    assert len(client.get(order).json()["entries"]) == 1
