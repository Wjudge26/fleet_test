---
type: object
cluster: access
universe: live
entity: app/main.py
status: verified
verified: 2026-12-27
revision: main@d33d212
description: The history handler builds the customer timeline from approved event fields.
---

# Customer history

The history handler builds the customer timeline from approved event fields.

## Why this shape

The staff record includes private repair details. The API selects public fields before the page can render them. [app/main.py:136](../../../../app/main.py#L136)

## Shape

- The customer query requires matching serial and owner. It returns serial, status and dated milestones for flag, dispatch, receipt and return in version order. Only a return includes the approved summary. [app/main.py:143](../../../../app/main.py#L143)
- Both page and API reject edit requests. [app/main.py:169](../../../../app/main.py#L169)
- Demo roles come from a header. [app/main.py:27](../../../../app/main.py#L27)

## Connected to

- **owns:** The public response field list.
- **owned-by:** The API builds the projection on demand.
- **joins:** [GPU](../placement/GPU.md) and [event](../service/Event.md) by serial.
- **looks-like-but-is-not:** Staff detail includes notes and bench data. [app/main.py:110](../../../../app/main.py#L110)

## If you change this

- **Hits:** Changing the filter affects the history API, [page](../../../../app/templates/history.html) and cross-customer tests.
- **Does not hit:** A new private event action falls outside the public action list. [app/main.py:146](../../../../app/main.py#L146)

## Surfaces

| Surface | Role |
|---|---|
| Customer page | Reads scoped history |
| Staff handlers | Write the underlying events |

## See

- Source: [app/main.py:143](../../../../app/main.py#L143)
- [Regression tests](../../../../tests/test_history.py)
