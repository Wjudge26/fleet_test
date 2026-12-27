---
type: object
cluster: placement
universe: live
entity: db/migrations/002_slots.sql
status: verified
verified: 2026-12-27
revision: main@d33d212
description: The slots table keeps a physical position even when the GPU leaves.
---

# Slot

The slots table keeps a physical position even when the GPU leaves.

## Why this shape

An empty position must appear in vacancy searches. The query starts with slots and left joins GPUs. [app/main.py:95](../../../../app/main.py#L95)

## Shape

- Positive position numbers are unique within a customer, site and tower. [db/migrations/002_slots.sql:15](../../../../db/migrations/002_slots.sql#L15)
- A unique GPU slot reference prevents double occupancy. The composite foreign key enforces ownership. [db/migrations/002_slots.sql:31](../../../../db/migrations/002_slots.sql#L31) and [db/migrations/002_slots.sql:39](../../../../db/migrations/002_slots.sql#L39)
- Received GPUs have no installed slot. [db/migrations/004_receiving.sql:4](../../../../db/migrations/004_receiving.sql#L4)

## Connected to

- **owns:** One physical address.
- **owned-by:** [Tower](Tower.md).
- **joins:** [GPU](GPU.md) on customer and slot ID.
- **looks-like-but-is-not:** The source position on an [event](../service/Event.md) records past occupancy.

## If you change this

- **Hits:** Vacancy filtering and [removal](../../processes/Removal.md) depend on the current slot reference.
- **Does not hit:** Flagging an issue keeps the position occupied. [app/main.py:251](../../../../app/main.py#L251)

## Surfaces

| Surface | Role |
|---|---|
| Seed SQL | Creates positions |
| Slot API | Reads vacancies |

## See

- Source: [db/migrations/002_slots.sql:15](../../../../db/migrations/002_slots.sql#L15)
- [Regression tests](../../../../tests/test_placement.py)
