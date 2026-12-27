---
type: process
consumes: [../objects/placement/GPU.md, ../objects/service/Event.md]
produces: [../objects/placement/GPU.md, ../objects/service/Event.md]
universe: live
status: verified
verified: 2026-12-27
revision: main@d33d212
description: Dispatch moves a removed GPU into transport custody.
---

# Dispatch to Dallas

Dispatch moves a removed GPU into transport custody.

## Input → Movement → Output

Staff submit the recorded source, destination, version and request ID for a serial. Dispatch validates the previous event. The GPU enters transit with a dated customer update.

## Why this shape

A fresh slot lookup might find a different occupant. The removal event provides the source for this shipment.

## Steps

1. Require Removed for a new dispatch. [app/main.py:205](../../../app/main.py#L205)
2. Read the removal at the submitted version and compare the saved destination and slot. [app/main.py:237](../../../app/main.py#L237)
3. Assign the transport team and append the event with the original position. [app/main.py:247](../../../app/main.py#L247) and [app/main.py:254](../../../app/main.py#L254)

## If you change this

- **Hits:** The [warehouse scan](Receipt.md) checks both the dispatch action and destination.
- **Does not hit:** The slot was already released at [removal](Removal.md). Dispatch never assigns a bench.

## Surfaces

| Surface | Role |
|---|---|
| Site staff | Confirms dispatch |
| Receiving page | Reads shipment details |

## See

- Objects: [GPU](../objects/placement/GPU.md) · [Event](../objects/service/Event.md)
- Source: [app/main.py:205](../../../app/main.py#L205)
- [Regression tests](../../../tests/test_handoff.py)
