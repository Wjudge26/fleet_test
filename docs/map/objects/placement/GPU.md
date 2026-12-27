---
type: object
cluster: placement
universe: live
entity: db/migrations/001_inventory.sql
status: verified
verified: 2026-12-27
revision: main@d33d212
description: The gpus row holds the current state of one serial across handoffs.
---

# GPU

The gpus row holds the current state of one serial across handoffs.

## Why this shape

A device still belongs in a serial search while it travels. The inventory view keeps GPUs with no matching slot. [db/migrations/003_transit.sql:13](../../../../db/migrations/003_transit.sql#L13)

## Shape

- Serial identifies the unit and customer_id identifies its owner. [db/migrations/001_inventory.sql:6](../../../../db/migrations/001_inventory.sql#L6)
- Version starts at zero. [db/migrations/003_service_events.sql:1](../../../../db/migrations/003_service_events.sql#L1)
- Removed, In transit and Received require a null slot. A destination accompanies an unplaced GPU. [db/migrations/004_receiving.sql:4](../../../../db/migrations/004_receiving.sql#L4) and [db/migrations/003_transit.sql:6](../../../../db/migrations/003_transit.sql#L6)

## Connected to

- **owns:** [Service events](../service/Event.md) ordered by version.
- **owned-by:** [Customer](Customer.md).
- **joins:** Current [slot](Slot.md) when installed.
- **looks-like-but-is-not:** A [work order](../service/WorkOrder.md) identifies a particular receipt.

## If you change this

- **Hits:** Changing placement states affects SQL checks, [lookup](../../processes/Lookup.md) and [receipt](../../processes/Receipt.md).
- **Does not hit:** Editing an internal note does not increment the service version. [app/main.py:272](../../../../app/main.py#L272)

## Surfaces

| Surface | Role |
|---|---|
| Service handlers | Write state and custody |
| Inventory and history | Read current status |

## See

- Source: [db/migrations/001_inventory.sql:6](../../../../db/migrations/001_inventory.sql#L6)
- [Regression tests](../../../../tests/test_lookup.py)
