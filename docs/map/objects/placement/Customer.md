---
type: object
cluster: placement
universe: live
entity: db/migrations/001_inventory.sql
status: verified
verified: 2026-12-27
revision: main@d33d212
description: The customers table identifies the business that owns a GPU.
---

# Customer

The customers table identifies the business that owns a GPU.

## Why this shape

Acme and Birch use the same tower and slot labels. A location alone cannot identify an owner.

## Shape

- The customer ID is the key that GPUs reference. [db/migrations/001_inventory.sql:1](../../../../db/migrations/001_inventory.sql#L1)
- The demo accepts staff and Acme roles. Customer queries filter on the role. [app/main.py:26](../../../../app/main.py#L26) and [app/main.py:83](../../../../app/main.py#L83)
- Compare the two Dallas installations. [db/seed.sql:19](../../../../db/seed.sql#L19)

## Connected to

- **owns:** [GPUs](GPU.md) and sites.
- **owned-by:** The customer catalog has no parent.
- **joins:** [Slots](Slot.md) by customer ID.
- **looks-like-but-is-not:** A custodian can move a GPU without acquiring it. [Receipt](../../processes/Receipt.md) changes custody.

## If you change this

- **Hits:** Renaming an ID affects the seeded records, role selection and [history filter](../access/History.md).
- **Does not hit:** A display name edit leaves physical slot IDs intact.

## Surfaces

| Surface | Role |
|---|---|
| Seed SQL | Writes demo customers |
| Inventory | Reads names and scopes rows |

## See

- Source: [db/migrations/001_inventory.sql:1](../../../../db/migrations/001_inventory.sql#L1)
- [Regression tests](../../../../tests/test_placement.py)
