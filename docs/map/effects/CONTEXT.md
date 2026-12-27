# What changes together?

Start with the row closest to the proposed change. Follow the record's **Hits** and **Does not hit** before expanding scope.

| Change | Open first | Regression evidence |
|---|---|---|
| Serial search or role | [Lookup](../processes/Lookup.md) · [Customer](../objects/placement/Customer.md) | [Lookup](../../../tests/test_lookup.py) · [inventory](../../../tests/test_inventory.py) |
| Ownership, location or vacancies | [Tower](../objects/placement/Tower.md) · [Slot](../objects/placement/Slot.md) · [GPU](../objects/placement/GPU.md) | [Placement](../../../tests/test_placement.py) |
| Fault and slot release | [Flag](../processes/Flag.md) · [Removal](../processes/Removal.md) | [Rollback and reuse](../../../tests/test_handoff.py#L67) |
| Transport custody or destination | [Dispatch](../processes/Dispatch.md) · [Event](../objects/service/Event.md) · [Receipt](../processes/Receipt.md) | [Reused slot](../../../tests/test_handoff.py#L109) · [invalid arrival](../../../tests/test_receiving.py#L95) |
| Bench, duplicate scan or order ID | [Receipt](../processes/Receipt.md) · [Work order](../objects/service/WorkOrder.md) | [Replay](../../../tests/test_receiving.py#L52) · [rollback and concurrency](../../../tests/test_receiving.py#L119) |
| Private fields or public dates | [Timeline](../processes/History.md) · [History fields](../objects/access/History.md) | [Visibility and isolation](../../../tests/test_history.py#L15) |

## FT-08

[Record a repair and test attempt](../../TICKETS.md#ft-08-record-a-repair-and-test-attempt) starts with the open [work order](../objects/service/WorkOrder.md) created at [receipt](../processes/Receipt.md). Follow its [event](../objects/service/Event.md) to the [staff detail query](../../../app/main.py#L119). Check [Acme history](../objects/access/History.md) before exposing any new fields.

The [proposed test_runs table](../../ARCHITECTURE.md#L36) describes planned storage. Compare it with [the actual order columns](../../../db/migrations/004_receiving.sql#L6). Confirm FT-06 and agree on the required test before implementation. FT-09 owns release approval.

## Incoming references

[Project instructions](../../../AGENTS.md) route agents here. [Database setup](../../../app/database.py#L18) tracks migration filenames. [Ticket descriptions](../../TICKETS.md) and the [demo](../../DEMO.md) reference existing app paths. No outside consumer of this map was identified in the local audit. Record any owner-reported external path on its target record before renaming it.
