---
type: object
cluster: service
universe: live
entity: db/migrations/004_receiving.sql
status: verified
verified: 2026-12-27
revision: main@d33d212
description: The work_orders table binds a bench assignment to a receipt event.
---

# Work order

The work_orders table binds a bench assignment to a receipt event.

## Why this shape

A retry after a lost response must return the same order. The handler reads the earlier result before checking the current transit state. [app/receiving.py:32](../../../../app/receiving.py#L32)

## Shape

- The generated order ID identifies the job. Serial and version uniquely reference an event. [db/migrations/004_receiving.sql:6](../../../../db/migrations/004_receiving.sql#L6)
- Bench choices must match the request model. Only one order per serial can have a null closed_at. [db/migrations/004_receiving.sql:12](../../../../db/migrations/004_receiving.sql#L12) and [app/receiving.py:9](../../../../app/receiving.py#L9)

## Connected to

- **owns:** The bench assignment and closure timestamp.
- **owned-by:** The [event](Event.md) selected by the receipt handler.
- **joins:** [Staff detail](../../../../app/main.py#L119) on serial and version.
- **looks-like-but-is-not:** An individual repair attempt is [planned in FT-08](../../../TICKETS.md#ft-08-record-a-repair-and-test-attempt).

## If you change this

- **Hits:** Changing the order key affects [receipt](../../processes/Receipt.md), replay, concurrent scans and staff detail.
- **Does not hit:** Bench changes do not set an installed [slot](../placement/Slot.md). The receipt writes custody and version. [app/receiving.py:49](../../../../app/receiving.py#L49)

## Surfaces

| Surface | Role |
|---|---|
| Warehouse receipt | Creates an order |
| Staff history | Reads order and bench |

## See

- Source: [db/migrations/004_receiving.sql:6](../../../../db/migrations/004_receiving.sql#L6)
- [Regression tests](../../../../tests/test_receiving.py)
