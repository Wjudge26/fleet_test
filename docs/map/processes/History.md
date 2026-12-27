---
type: process
consumes: [../objects/placement/Customer.md, ../objects/placement/GPU.md, ../objects/service/Event.md]
produces: [../objects/access/History.md]
universe: live
status: verified
verified: 2026-12-27
revision: main@d33d212
description: Acme sees three updates through receipt, then one approved summary at return dispatch.
---

# Read the customer timeline

Acme sees three dated updates through receipt. Return dispatch adds the approved summary once.

## Input → Movement → Output

A demo viewer opens a serial. The server applies the role and selects fields. The API returns history or the page renders it.

## Why this shape

A removal contains internal location data. Selecting allowed actions and fields prevents private details from appearing when new staff actions are added.

## Steps

1. Use staff detail for the staff role. [app/main.py:139](../../../app/main.py#L139)
2. For Acme, include flag, dispatch, receive and release. Join the summary by serial and shipment version. Filter ownership and order dated milestones by version. [app/main.py:143](../../../app/main.py#L143)
3. Return 404 for a missing or foreign GPU. The page uses the same handler and both paths reject edits. [app/main.py:155](../../../app/main.py#L155) and [app/main.py:163](../../../app/main.py#L163) and [app/main.py:169](../../../app/main.py#L169)

## If you change this

- **Hits:** Changing event visibility affects both the JSON and HTML responses. Check Birch isolation and private fields.
- **Does not hit:** Reading history never writes an order or changes the event sequence.

## Surfaces

| Surface | Role |
|---|---|
| History API | Selects public fields |
| History page | Renders the response |

## See

- Objects: [Customer](../objects/placement/Customer.md) · [GPU](../objects/placement/GPU.md) · [Event](../objects/service/Event.md) · [History](../objects/access/History.md)
- Source: [app/main.py:139](../../../app/main.py#L139)
- [Regression tests](../../../tests/test_history.py)
