---
type: process
consumes: [../objects/placement/GPU.md, ../objects/service/Event.md]
produces: [../objects/placement/GPU.md, ../objects/service/Event.md, ../objects/service/WorkOrder.md]
universe: live
status: verified
verified: 2026-12-27
revision: main@d33d212
description: Warehouse staff confirm delivery and open a work order in one transaction.
---

# Receive at a bench

Warehouse staff confirm delivery and open a work order in one transaction.

## Input → Movement → Output

Scan a serial and submit the destination, bench, version and request ID. The server matches the dispatch. A successful POST returns 201 with the receipt and order.

## Why this shape

A double scan could create two jobs. A failed order insert could leave a GPU marked Received without a job. The handler locks the GPU and writes all three records together.

## Steps

1. Check the staff scan page, POST route and allowed benches. [app/main.py:166](../../../app/main.py#L166) and [app/main.py:190](../../../app/main.py#L190) and [app/receiving.py:13](../../../app/receiving.py#L13)
2. Lock the GPU. Return a matching saved result before checking transit state. Reject changes to a reused request. [app/receiving.py:21](../../../app/receiving.py#L21) and [app/receiving.py:32](../../../app/receiving.py#L32)
3. Validate transit, version and destination. Update custody and copy the matching dispatch into a receipt event. [app/receiving.py:44](../../../app/receiving.py#L44) and [app/receiving.py:53](../../../app/receiving.py#L53)
4. Insert the order or raise a conflict so the transaction rolls back. [app/receiving.py:64](../../../app/receiving.py#L64)

## If you change this

- **Hits:** Changes affect replay, concurrent scans, the staff bench display and [history](History.md).
- **Does not hit:** Receipt leaves the customer and installed position alone. Repair attempts are [future work](../effects/CONTEXT.md#ft-08).

## Surfaces

| Surface | Role |
|---|---|
| Receiving page | Reads the serial and submits a bench |
| Receipt API | Writes custody, event and order |

## See

- Objects: [GPU](../objects/placement/GPU.md) · [Event](../objects/service/Event.md) · [WorkOrder](../objects/service/WorkOrder.md)
- Source: [app/main.py:166](../../../app/main.py#L166)
- [Regression tests](../../../tests/test_receiving.py)
