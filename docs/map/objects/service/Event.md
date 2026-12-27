---
type: object
cluster: service
universe: live
entity: db/migrations/003_service_events.sql
status: verified
verified: 2026-12-27
revision: main@d33d212
description: A gpu_events row captures one version of a GPU handoff.
---

# Service event

A gpu_events row captures one version of a GPU handoff.

## Why this shape

After removal another GPU can occupy the original slot. Dispatch needs the saved removal record to identify the source. [app/main.py:237](../../../../app/main.py#L237)

## Shape

- Serial and positive version identify the event. Actor and request ID identify a retry. [db/migrations/003_service_events.sql:3](../../../../db/migrations/003_service_events.sql#L3)
- The event retains the source slot and address. [db/migrations/003_service_events.sql:13](../../../../db/migrations/003_service_events.sql#L13)
- Custody, status and destination were added for transport. [db/migrations/003_transit.sql:8](../../../../db/migrations/003_transit.sql#L8)

## Connected to

- **owns:** The handoff snapshot.
- **owned-by:** One [GPU](../placement/GPU.md).
- **joins:** [Work order](WorkOrder.md) by serial and version.
- **looks-like-but-is-not:** A [customer update](../access/History.md) exposes selected fields only.

## If you change this

- **Hits:** Changing request identity affects site retries and [receipt replay](../../processes/Receipt.md).
- **Does not hit:** A removal event frees a position without publishing a new customer milestone. [app/main.py:202](../../../../app/main.py#L202)

## Surfaces

| Surface | Role |
|---|---|
| Site and warehouse handlers | Append events |
| Staff detail | Reads the sequence by version |

## See

- Source: [db/migrations/003_service_events.sql:3](../../../../db/migrations/003_service_events.sql#L3)
- [Regression tests](../../../../tests/test_handoff.py)
