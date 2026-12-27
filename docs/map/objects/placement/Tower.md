---
type: object
cluster: placement
universe: live
entity: db/migrations/002_slots.sql
status: verified
verified: 2026-12-27
revision: main@d33d212
description: The towers table identifies a rack within a customer site in sites.
---

# Tower and site

The towers table identifies a rack within a customer site in sites.

## Why this shape

Dallas T-07 occurs twice in the [seed](../../../../db/seed.sql#L8). Scoping it by site and customer keeps the two installations distinct.

## Shape

- Sites use customer and site. Towers add the tower name to that key. [db/migrations/002_slots.sql:1](../../../../db/migrations/002_slots.sql#L1)
- A slot references the full tower key. [db/migrations/002_slots.sql:21](../../../../db/migrations/002_slots.sql#L21)

## Connected to

- **owns:** [Positions](Slot.md) in a tower.
- **owned-by:** A site under one [customer](Customer.md).
- **joins:** Inventory through the slot catalog. [app/main.py:96](../../../../app/main.py#L96)
- **looks-like-but-is-not:** A warehouse bench belongs to a [job](../service/WorkOrder.md).

## If you change this

- **Hits:** Changing the key affects slot references and the seed joins.
- **Does not hit:** A tower label change does not rewrite the location recorded in an earlier [event](../service/Event.md).

## Surfaces

| Surface | Role |
|---|---|
| Seed SQL | Creates sites and towers |
| Slot catalog | References the tower key |

## See

- Source: [db/migrations/002_slots.sql:1](../../../../db/migrations/002_slots.sql#L1)
- [Regression tests](../../../../tests/test_placement.py)
