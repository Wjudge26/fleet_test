import os

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.database import SQL_DIR, connect, initialize
from app.main import app


@pytest.fixture(autouse=True)
def require_test_database():
    if os.getenv("PGDATABASE") != "fleet_test" or os.getenv("PGHOST") != "test-db":
        raise RuntimeError("Use the disposable Compose tests service")


def test_catalog_and_customer_scope():
    with TestClient(app) as client:
        staff = {"X-Demo-Role": "staff"}
        acme = {"X-Demo-Role": "acme"}
        catalog = client.get("/api/slots", headers=staff).json()
        installed = [s for s in catalog if s["serial"]]
        assert {(s["customer_id"], s["serial"], s["site"], s["tower"], s["slot"])
                for s in installed} == {
            ("acme", "G-104", "Dallas", "T-07", 3),
            ("birch", "G-106", "Dallas", "T-07", 3),
        }
        assert len({s["slot_id"] for s in installed}) == 2
        available = client.get("/api/slots?available=true", headers=acme).json()
        assert {(s["site"], s["tower"], s["slot"]) for s in available} == {
            ("Austin", "T-12", 5), ("Dallas", "T-07", 4)
        }
        assert all(s["serial"] is None and s["customer_id"] == "acme" for s in available)
        assert all(s["customer_id"] == "acme" for s in client.get("/api/slots", headers=acme).json())
        assert any(s["customer_id"] == "birch" and not s["serial"] for s in catalog)
        assert client.get("/api/slots").status_code == 422
        page = client.get("/?available=true", headers=acme).text
        assert "Austin" in page and "Birch" not in page and "G-104" not in page


@pytest.mark.parametrize("upgrade", [False, True])
def test_placement_setup(upgrade):
    with connect() as db, db.transaction(force_rollback=True):
        db.execute("CREATE SCHEMA placement_check")
        db.execute("SET LOCAL search_path TO placement_check")
        if upgrade:
            original = SQL_DIR / "migrations" / "001_inventory.sql"
            db.execute(original.read_text(encoding="utf-8"))
            db.execute("CREATE TABLE migrations (filename text PRIMARY KEY)")
            db.execute("INSERT INTO migrations VALUES (%s)", (original.name,))
            db.execute("INSERT INTO customers VALUES ('acme', 'Acme'), ('birch', 'Birch')")
            db.execute("""INSERT INTO gpus VALUES
                ('G-104', 'acme', 'Dallas', 'T-07', 3, 'In service', 'Fan checked'),
                ('G-106', 'birch', 'Dallas', 'T-07', 3, 'In service', ''),
                ('G-200', 'acme', 'Houston', 'T-22', 8, 'Installed', 'Keep this')""")
            before = db.execute("SELECT * FROM gpus ORDER BY serial").fetchall()

        initialize(db)
        installed = db.execute("SELECT * FROM gpu_inventory ORDER BY serial").fetchall()
        if upgrade:
            assert installed == before
        else:
            assert [row["serial"] for row in installed] == ["G-104", "G-106"]
        slots = db.execute("SELECT * FROM slots ORDER BY slot_id").fetchall()
        initialize(db)
        assert db.execute("SELECT * FROM gpu_inventory ORDER BY serial").fetchall() == installed
        assert db.execute("SELECT * FROM slots ORDER BY slot_id").fetchall() == slots

        with pytest.raises(psycopg.errors.UniqueViolation), db.transaction():
            db.execute("""INSERT INTO gpus (serial, customer_id, slot_id, status)
                          SELECT 'G-300', customer_id, slot_id, status FROM gpus WHERE serial = 'G-104'""")
        with pytest.raises(psycopg.errors.ForeignKeyViolation), db.transaction():
            db.execute("UPDATE gpus SET slot_id = (SELECT slot_id FROM slots WHERE customer_id = 'birch' AND slot = 4) "
                       "WHERE serial = 'G-104'")
        with pytest.raises(psycopg.errors.ForeignKeyViolation), db.transaction():
            db.execute("UPDATE gpus SET slot_id = -1 WHERE serial = 'G-104'")
        assert db.execute("SELECT * FROM gpu_inventory ORDER BY serial").fetchall() == installed

        db.execute("""UPDATE gpus SET slot_id = (SELECT slot_id FROM slots WHERE site = 'Austin' AND slot = 5)
                      WHERE serial = 'G-104'""")
        db.execute("""INSERT INTO gpus (serial, customer_id, slot_id, status)
                      SELECT 'G-300', customer_id, slot_id, 'Installed' FROM slots
                      WHERE customer_id = 'acme' AND site = 'Dallas' AND slot = 3""")
        initialize(db)
        assert db.execute("SELECT site FROM gpu_inventory WHERE serial = 'G-104'").fetchone()["site"] == "Austin"
