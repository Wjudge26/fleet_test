# GPU inventory

See [the system diagram](SYSTEM.md) for the roles and [the warehouse screen](UI.md) for an example.

The inventory page accepts a serial scan with Enter. The exact serial wins over an uppercase fallback. The server limits results to the simulated role. Lookup reads placement without moving the GPU.

Migration 002 backfills sites, towers and slots. Each installed GPU references one slot. A unique constraint on `gpus.slot_id` prevents a second occupant. The customer and slot must match the same catalog row. The `gpu_inventory` view keeps the original placement fields for inventory and API reads. The Open slots page lists catalog positions without an occupant. The JSON endpoint `GET /api/slots?available=true` requires a demo role header.

The API uses a simulated role header. Staff can edit the note in one transaction. A retry replaces it with the same value. Acme reads use a fixed customer key in the query and omit the note. The local role switch offers no real authentication.

## Proposed PostgreSQL design

The [return rule](DECISIONS.md) requires a list of real slots, including empty ones. For G-104 we need to query the current holder and location, the vacant slots at all Acme sites, the active job, the dated history and the smaller history for Acme. A warehouse worker needs all open jobs in their queue, oldest first.

```mermaid
erDiagram
    CUSTOMERS ||--o{ GPUS : owns
    CUSTOMERS ||--o{ SITES : operates
    SITES ||--o{ TOWERS : contains
    TOWERS ||--o{ SLOTS : contains
    SLOTS o|--o| GPUS : houses
    GPUS ||--o{ GPU_EVENTS : records
    GPUS ||--o{ WORK_ORDERS : requires
    WORK_ORDERS ||--o{ TEST_RUNS : records
    WORK_ORDERS o|--o{ GPU_EVENTS : groups
```

Keep one FastAPI app and one PostgreSQL database. Use a shared Python function for move rules and transactions. The staff page and API both use those rules. Separate databases for warehouse and customer screens would require reconciliation on every move. Consider a separate read service only after a measured workload justifies it.

| Table | Key and purpose | Protection |
|---|---|---|
| customers, sites, towers, slots | Keep customers.id. Identify a site by customer and site code, a tower by site and tower code and a slot by tower and positive position. Give each slot a stable slot_id. | Carry customer_id through composite foreign keys. Make customer_id and slot_id a unique pair for the GPU reference. Each position is unique in its tower. |
| gpus | Keep serial as primary key and customer_id fixed. Add status, version, custodian, nullable slot_id and a non-slot location for transit, bench or staging. | A composite foreign key on customer_id and slot_id enforces the return rule. A unique index on non-null slot_id enforces one occupant. A check requires exactly one location type. Installed and flagged cards require a slot. The app's database role needs no permission to edit ownership once separate roles exist. |
| gpu_events | Each row has an event ID, serial, version, time in UTC, actor, action, old and new placement, optional job, and a separate approved public milestone. | Unique serial and version. Keep dated placement labels for renamed towers. Give staff a correction action that appends an event. Customers receive an allowlist of public fields. |
| work_orders | Store an order ID, serial, receipt time, status, assigned bench, private diagnosis, repair revision, approved summary and close time. | A partial unique index on serial where closed_at is null allows one active job. Keep the job open through installation or an approved terminal outcome. |
| test_runs | Use order ID and attempt number as the key. Save repair revision, result, test type, time and technician. | Keep previous attempts. A pass for an old revision cannot release a newly repaired card. |
| request receipts | Store actor ID, request ID, operation, serial, normalized inputs and successful response. | Unique actor and request ID. Check permission before replay. Reject reuse with different inputs. Keep receipts separate from the public timeline. |

### Receipt contract for FT-06

The [receiving page](UI.md) uses the existing FastAPI app and its HTML templates. A separate frontend service would add a second build and duplicate the request types for one form. Keep a single application while the staff and customer screens use the same release cycle.

The receiving form reads the current version from the dispatched GPU. The seeded G-104 reaches version 3 after the flag, removal and dispatch. Staff send `POST /api/gpus/G-104/receive` with version 3, Dallas warehouse, bench B-02 and a UUID request ID. PostgreSQL locks the GPU and checks the actor's request ID before the transition. The transaction updates custody, appends a receipt and inserts the work order. A partial unique index permits one open order per serial. The event and order share the serial and version. Together they supply the original 201 response with its order ID, bench, receipt time, serial, status and version 4.

An identical retry returns the original response. A second receipt under a fresh ID returns 409. Reject a missing bench with 422 and a customer write with 403. A missing serial returns 404. On failure, roll back the entire change and preserve the original placement. See [FT-06](TICKETS.md#ft-06-receive-one-shipment-at-the-warehouse). Run the local app with `docker compose up -d --wait`. [The runbook](RUNBOOK.md) covers first builds and tests.

### Inventory queries

The GPU row is the sole source of current placement. A free slot is a row in slots with no GPU referencing it. The tower view starts with slots and left joins GPUs. Do not maintain a second occupied flag or infer a slot from a gap in numbering. A staff search reads the serial primary key. For customer inventory, index customer_id and serial and fetch the next bounded page ordered by serial. Index the warehouse queue by status, received time and order ID for active jobs. The unique serial and version index supports a reverse history scan.

For Acme reads, first restrict GPUs by the actor's customer ID. Join events through that scoped GPU and project only published fields. Apply the same scope to counts and slot options. Keep staff notes and test payloads out of the projection. Reject customer writes before looking up the target. Bind a real actor to a server session before real access.

### Walk through an installation

1. The technician scans G-104 and Acme's Austin T-12 slot 5. FastAPI validates the simulated role, serial, slot ID, request ID and expected version. The client supplies no owner.
2. Begin a transaction. Serialize the request ID using a unique receipt row. Replay an identical completed request before checking the current version. Reusing a key with a different target returns 409.
3. Lock the GPU row, then the job and destination slot in that order. Recheck the version, eligible state, latest test, original customer and vacancy. Use the same lock order for competing writes.
4. Update the GPU, increment its version, close the job and insert the dated event and response in that transaction. Only acknowledge success after commit. If history insertion fails, the transaction rolls back. A retry after an uncertain response uses the same ID.
5. If G-104 and another Acme card race for the same slot, one commits. The other sees the occupied slot or hits its unique index. Roll back and return 409. A Birch destination also fails. Both failures preserve the prior card, job and history. An out-of-scope customer lookup returns 404.

### Migration and proof

The placement tests run startup twice on a fresh schema and on an upgrade with saved notes. They compare every original GPU row with the upgraded inventory view, reject duplicate and foreign slot claims and exercise a reseed after replacement. Until removal rules are settled, all GPUs require a slot. A future migration must support off-site custody before removal can be recorded.

Run two independent connections against the same destination and assert one occupant, one install event and one closed job. Also test a double scan with the same key, a fresh duplicate receipt, an outdated version and a failed event insert. These checks are planned. The existing setup test covers inventory, note persistence and simulated customer access.
