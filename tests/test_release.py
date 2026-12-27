from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from test_receiving import ACME, GPU, STAFF, client
from test_repair import receive_order

QA = {"X-Demo-Role": "qa_lead"}
SUMMARY = "Cooling test passed."
HISTORY = GPU + "/history"


def decision(version):
    return dict(version=version, request_id=str(uuid4()), summary=SUMMARY)


def record(client, order, version, **fields):
    body = dict(version=version, request_id=str(uuid4()), **fields)
    response = client.post(order + "/entries", json=body)
    assert response.status_code == 201, response.text


def test_release_requires_current_evidence(client):
    order = receive_order(client)
    approve, release = order + "/approve", order + "/release"
    staff = client.get(GPU).json()
    public = client.get(HISTORY, headers=ACME).json()

    def blocked(url, version):
        before = client.get(order).json()
        assert client.post(url, headers=QA, json=decision(version)).status_code == 409
        assert client.get(order).json() == before
        assert client.get(GPU).json() == staff
        assert client.get(HISTORY, headers=ACME).json() == public

    blocked(approve, 0)
    blocked(release, 0)
    record(client, order, 0, temperature_c=80)
    blocked(release, 1)
    original = decision(1)
    assert client.post(approve, headers=QA, json=original).status_code == 200
    record(client, order, 1, diagnosis="Stalled fan", work_done="Replaced fan")
    blocked(release, 1)
    blocked(approve, 2)
    blocked(release, 2)
    record(client, order, 2, temperature_c=72)
    blocked(release, 3)
    assert client.post(approve, headers=QA, json=decision(3)).status_code == 200
    assert client.post(release, headers=QA, json=dict(original, version=3)).status_code == 409
    record(client, order, 3, temperature_c=81)
    blocked(approve, 4)
    blocked(release, 4)


def test_qa_dispatch_and_scoped_replay(client):
    order = receive_order(client)
    approve, release = order + "/approve", order + "/release"
    record(client, order, 0, diagnosis="Private thermal fault", work_done="Replaced fan")
    record(client, order, 1, temperature_c=76.5)
    first = client.get(HISTORY, headers=ACME).json()
    page = order.removeprefix("/api")
    assert client.get(page + "?qa=true", headers=ACME).status_code == 403
    assert "Approve summary" not in client.get(page).text
    assert "Approve summary" in client.get(page + "?qa=true").text
    approval, shipment = decision(2), decision(2)
    for role in (STAFF, ACME):
        assert client.post(approve, headers=role, json=approval).status_code == 403
    approved = client.post(approve, headers=QA, json=approval)
    assert approved.status_code == 200, approved.text
    assert approved.json()["approved_by"] == "qa_lead" and approved.json()["attempt"] == 1
    assert client.post(approve, headers=QA, json=approval).json() == approved.json()
    assert "Dispatch to Acme" in client.get(page + "?qa=true").text
    for path, body in ((approve, approval), (release, decision(2))):
        changed = dict(body, summary="Private thermal fault")
        assert client.post(path, headers=QA, json=changed).status_code in (409, 422)
    assert client.get(HISTORY, headers=ACME).json() == first
    for role in (STAFF, ACME):
        assert client.post(release, headers=role, json=shipment).status_code == 403

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: client.post(release, headers=QA, json=shipment), range(2)))
    assert all(response.status_code == 200 for response in responses)
    saved = responses[0].json()
    assert responses[1].json() == saved
    with TestClient(app, headers=STAFF) as restarted:
        assert restarted.post(release, headers=QA, json=shipment).json() == saved
        for changed in (decision(2), dict(shipment, version=1)):
            assert restarted.post(release, headers=QA, json=changed).status_code == 409
        gpu = restarted.get(GPU).json()
        assert gpu["status"] == "Returning" and gpu["customer_id"] == "acme" and gpu["slot_id"] is None
        assert gpu["custodian"] == "Transport team" and gpu["destination"] == "Acme"
        assert [e["action"] for e in gpu["events"]].count("release") == 1
        assert gpu["events"][-1]["order_id"] == saved["order_id"]
        assert gpu["events"][-1]["approved_at"] == approved.json()["approved_at"]
        assert "Returning to Acme" in restarted.get(page).text
        assert restarted.get(order).json()["closed_at"] is None
        assert restarted.post(order + "/entries", json=dict(
            version=2, request_id=str(uuid4()), temperature_c=90,
        )).status_code == 409
        public = restarted.get(HISTORY, headers=ACME)
        events = public.json()["events"]
        assert events[:-1] == first["events"] and events[-1]["summary"] == SUMMARY
        assert set(events[-1]) == {"milestone", "occurred_at", "summary"}
        assert events[-1]["occurred_at"] == gpu["events"][-1]["occurred_at"]
        page = restarted.get("/gpus/G-104/history", headers=ACME)
        for response in (public, page):
            assert response.text.count(SUMMARY) == 1
            for private in ("Private thermal fault", "Replaced fan", "76.5", "B-02", "qa_lead", "Transport team"):
                assert private not in response.text
        assert restarted.get("/api/gpus/G-106/history", headers=ACME).status_code == 404
        assert restarted.get(order, headers=ACME).status_code == 403
