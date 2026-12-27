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

The [staff queue](../../../app/main.py#L315) lists open orders by receipt time. [Recording work](../../../app/main.py#L379) locks one order before checking its history. The [repair and test migration](../../../db/migrations/005_test_runs.sql) stores each revision and attempt. See [decision 004](../../DECISIONS.md#004-pass-the-simulated-cooling-test-at-80c-or-below) and [repair checks](../../../tests/test_repair.py).

## FT-09

[Warehouse QA approval and dispatch](../../../app/release.py#L6) recheck the current test under lock. [Approval evidence](../../../db/migrations/006_release.sql) stays private. At shipment only the approved summary joins [Acme history](../objects/access/History.md). [Release checks](../../../tests/test_release.py) cover invalidation, retry and customer scope. FT-10 starts with a returning GPU, its original customer and an open order.

## Incoming references

[Project instructions](../../../AGENTS.md) route agents here. [Database setup](../../../app/database.py#L18) tracks migration filenames. [Ticket descriptions](../../TICKETS.md) and the [demo](../../DEMO.md) reference existing app paths. No outside consumer of this map was identified in the local audit. Record any owner-reported external path on its target record before renaming it.
