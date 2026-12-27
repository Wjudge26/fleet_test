import os

from fastapi.testclient import TestClient

from app.main import app
from app.database import connect


def test_serial_lookup():
    if os.getenv("PGDATABASE") != "fleet_test" or os.getenv("PGHOST") != "test-db":
        raise RuntimeError("Run this test with the Compose tests service")

    staff = {"X-Demo-Role": "staff"}
    acme = {"X-Demo-Role": "acme"}
    with TestClient(app) as client:
        before = client.get("/api/gpus/G-104", headers=staff).json()
        match = client.get("/", params={"serial": " g-104 "})
        assert match.status_code == 200
        assert all(value in match.text for value in ("G-104", "Acme", "Dallas", "T-07", "In service"))
        assert "G-106" not in match.text

        for serial, headers in [("unknown", staff), ("G-106", acme)]:
            miss = client.get("/", params={"serial": serial}, headers=headers)
            assert miss.status_code == 200
            assert "GPU not found" in miss.text
            assert "G-104" not in miss.text and "Birch" not in miss.text

        assert "Enter a GPU serial" in client.get("/?serial=").text
        assert "G-106" in client.get("/").text
        assert client.get("/api/gpus/G-104", headers=staff).json() == before

        with connect() as db:
            db.execute("""INSERT INTO gpus (serial, customer_id, slot_id, status)
                          SELECT CASE WHEN site = 'Austin' THEN 'aBc-9001' ELSE 'ABC-9001' END,
                                 customer_id, slot_id, 'Installed'
                          FROM slots WHERE customer_id = 'acme' AND slot IN (4, 5)""")
        try:
            result = client.get("/", params={"serial": "aBc-9001"}).text
            assert "Austin" in result and "Dallas" not in result
        finally:
            with connect() as db:
                db.execute("DELETE FROM gpus WHERE serial IN ('aBc-9001', 'ABC-9001')")
