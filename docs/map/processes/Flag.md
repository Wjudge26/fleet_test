---
type: process
consumes: [../objects/placement/GPU.md, ../objects/placement/Slot.md]
produces: [../objects/placement/GPU.md, ../objects/service/Event.md]
universe: live
status: verified
verified: 2026-12-27
revision: main@d33d212
description: A staff flag records the symptom while the GPU stays in place.
---

# Report a fault

A staff flag records the symptom while the GPU stays in place.

## Input → Movement → Output

Staff submit a symptom, version and request ID. The handler records the fault. A new flag returns a versioned event.

## Why this shape

A reported fault alone cannot establish that the technician took the GPU out. The position must stay occupied until [removal](Removal.md).

## Steps

1. Validate a nonempty symptom and action fields. [app/main.py:42](../../../app/main.py#L42)
2. Admit Installed or In service, check staff access and lock the GPU. [app/main.py:197](../../../app/main.py#L197) and [app/main.py:217](../../../app/main.py#L217)
3. Check for replay and stale state, retain the slot and save the event with Issue reported. [app/main.py:224](../../../app/main.py#L224) and [app/main.py:251](../../../app/main.py#L251)

## If you change this

- **Hits:** The removal precondition and [customer history](History.md) both use the flag.
- **Does not hit:** The slot stays occupied. No warehouse order is created at this step.

## Surfaces

| Surface | Role |
|---|---|
| Staff | Reports the symptom |
| History | Reads the public update |

## See

- Objects: [GPU](../objects/placement/GPU.md) · [Slot](../objects/placement/Slot.md) · [Event](../objects/service/Event.md)
- Source: [app/main.py:42](../../../app/main.py#L42)
- [Regression tests](../../../tests/test_handoff.py)
