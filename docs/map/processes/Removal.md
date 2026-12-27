---
type: process
consumes: [../objects/placement/GPU.md, ../objects/placement/Slot.md]
produces: [../objects/placement/GPU.md, ../objects/service/Event.md]
universe: live
status: verified
verified: 2026-12-27
revision: main@d33d212
description: A staff removal frees the occupied slot and records its original address.
---

# Confirm physical removal

A staff removal frees the occupied slot and records its original address.

## Input → Movement → Output

Staff submit serial, version, request ID, source slot and destination. The transaction checks the physical position. The GPU becomes Removed and the slot becomes vacant.

## Why this shape

Dispatch must still identify the original GPU after someone reuses the slot. The event holds a snapshot. [app/main.py:254](../../../app/main.py#L254)

## Steps

1. Require a Flagged unit and the Dallas warehouse destination for a new removal. [app/main.py:200](../../../app/main.py#L200) and [app/main.py:53](../../../app/main.py#L53)
2. Check the locked GPU against the submitted version and source. [app/main.py:234](../../../app/main.py#L234) and [app/main.py:245](../../../app/main.py#L245)
3. Clear the slot and insert the event in the same transaction. A failed insert aborts the change. [app/main.py:249](../../../app/main.py#L249) and [app/main.py:262](../../../app/main.py#L262)

## If you change this

- **Hits:** Vacancies and [dispatch](Dispatch.md) depend on when the slot clears and what the removal event saves.
- **Does not hit:** This action adds no public milestone. The [history](History.md) response still includes current status. [app/main.py:202](../../../app/main.py#L202)

## Surfaces

| Surface | Role |
|---|---|
| Technician | Confirms removal |
| Vacancy API | Reads released capacity |

## See

- Objects: [GPU](../objects/placement/GPU.md) · [Slot](../objects/placement/Slot.md) · [Event](../objects/service/Event.md)
- Source: [app/main.py:200](../../../app/main.py#L200)
- [Regression tests](../../../tests/test_handoff.py)
