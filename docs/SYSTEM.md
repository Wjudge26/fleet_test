# How Fleet Test works

One local web app serves three views. Each scan reaches the same API. The API checks who is acting and whether the move is allowed. PostgreSQL saves the placement and the dated event together. The customer sees only the approved parts of that event.

![System overview](SYSTEM.png)

```mermaid
flowchart TD
    Site[Site technician] -->|Flag, remove, install| UI[Web app]
    Warehouse[Warehouse team] -->|Receive, repair, test, release| UI
    Customer[Customer] -->|Read own progress| UI
    UI -->|Serial and action| API[FastAPI]
    API -->|Check role and current state| DB[(PostgreSQL)]
    DB -->|Placement, job and events| API
    API -->|Allowed fields only| UI
    DB -.->|Later, dated history| Reports[Reports and repair estimates]
```

## What one scan does

The warehouse worker scans G-104, checks Acme and bench B-02, and selects **Receive GPU**. The server checks the card is in transit. One database transaction records receipt, work order WO-218 and a public milestone. Acme sees "Received at the warehouse" on refresh. The bench and private diagnosis stay internal. A second scan cannot open another order.

These are proposed interfaces. See the [screen plan](UI.md), [PostgreSQL relationships](ARCHITECTURE.md) and [backlog](TICKETS.md).
