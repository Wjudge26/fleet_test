---
type: process
consumes: [../objects/placement/Customer.md, ../objects/placement/GPU.md, ../objects/placement/Slot.md]
produces: []
universe: live
status: verified
verified: 2026-12-27
revision: main@d33d212
description: Staff and Acme can find a visible GPU after it leaves its tower.
---

# Look up a serial

Staff and Acme can find a visible GPU after it leaves its tower.

## Input → Movement → Output

Enter a serial on the inventory page. The server filters by demo role and serial. Staff can open the full detail. The output is a view of existing records.

## Why this shape

An inner join to slots would drop uninstalled GPUs from the results. [db/migrations/003_transit.sql:13](../../../db/migrations/003_transit.sql#L13)

## Steps

1. Read the demo header and select the inventory or vacancy path. [app/main.py:58](../../../app/main.py#L58)
2. Match the serial or its uppercase form in the scoped inventory query. [app/main.py:77](../../../app/main.py#L77)
3. For direct serial requests, select staff detail or customer fields. An absent or out-of-scope GPU returns 404. [app/main.py:105](../../../app/main.py#L105) and [app/main.py:125](../../../app/main.py#L125)

## If you change this

- **Hits:** Changing serial matching also affects receiving scans through inventory_rows. [app/main.py:171](../../../app/main.py#L171)
- **Does not hit:** The exact serial history query has its own filter. [app/main.py:147](../../../app/main.py#L147)

## Surfaces

| Surface | Role |
|---|---|
| Inventory page | Reads cards |
| Serial API | Reads one GPU |

## See

- Objects: [Customer](../objects/placement/Customer.md) · [GPU](../objects/placement/GPU.md) · [Slot](../objects/placement/Slot.md)
- Source: [app/main.py:58](../../../app/main.py#L58)
- [Regression tests](../../../tests/test_lookup.py)
