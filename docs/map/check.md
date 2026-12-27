pass

Reviewed on 2026-12-27 against main at d33d212. Verification covers source inspection and map navigation. The regression links identify tests to run when changing behavior.

All 13 records were reachable from the catalog within two links. Checked 65 distinct source locations on the records. The repository link check passed after this report supplied the missing review target.

- Catalog → FT-08 → work order → receipt transaction → [rollback and concurrent scans](../../tests/test_receiving.py#L119).
- FT-08 → customer history → [Acme and Birch isolation](../../tests/test_history.py#L60).
- [Project plan](../ARCHITECTURE.md#L36) lists test attempts. The [receipt migration](../../db/migrations/004_receiving.sql#L6) defines the current order. Repair and release remain planned.
- [Map maintenance](CONTEXT.md) lists the repeatable commands. Verify external paths with the owner before any future move.
