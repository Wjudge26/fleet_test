import os

from fastapi.testclient import TestClient

from app.main import app


def test_inventory():
    if os.getenv("PGDATABASE") != "fleet_test" or os.getenv("PGHOST") != "test-db":
        raise RuntimeError("Run this test with the Compose tests service")

    staff = {"X-Demo-Role": "staff"}
    customer = {"X-Demo-Role": "acme"}
    path = "/api/gpus/G-104"
    note = {"internal_note": "Checked the fan"}
    with TestClient(app) as client:
        assert client.get("/").text.count("G-104") == 1
        customer_page = client.get("/", headers=customer)
        assert "G-104" in customer_page.text and "G-106" not in customer_page.text
        assert client.put(f"{path}/note", json=note, headers=staff).status_code == 200
        assert client.put(f"{path}/note", json={}, headers=staff).status_code == 422
        assert client.put(f"{path}/note", json=note, headers=customer).status_code == 403
        assert client.get("/api/gpus/G-106", headers=customer).status_code == 404
        assert client.get(path, headers=customer).json() == {
            "serial": "G-104", "site": "Dallas", "tower": "T-07", "slot": 3, "status": "In service"
        }

    with TestClient(app) as restarted:
        assert restarted.get("/").text.count("G-104") == 1
        assert restarted.get(path, headers=staff).json()["internal_note"] == note["internal_note"]
