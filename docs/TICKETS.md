# Fleet Test backlog

Use the [private Fleet Test board](https://trello.com/b/OeLd7RBF/fleet-test) for live status, checklists and review evidence. The status below records the FT-01 through FT-03 verification checkpoint. The board description covers setup and sprint goals.

Billy owns product decisions and implementation. The main chat coordinates changes. A reviewer checks each demo against [the spec](SPEC.md). Use the same FT number in Trello, commits and test evidence. [Worker screen](UI.md) · [System overview](SYSTEM.md)

## Board rules

Keep blocked or future work in Backlog. Move a card to Ready when its blockers clear and its dependencies have evidence. Each contributor takes one item into Building at a time. In review needs a change and a reproducible example. Verified needs the observed result plus the preserved behavior. Released means Billy demonstrated it in the local release. Add the blocker and next action to the card whenever work stops. Sprint labels express intended order. Agree on dates after Billy gives capacity.

## Milestones and parallel work

A milestone names a result to demonstrate. Sprint labels show intended timing. The FT number stays with a ticket when its schedule changes. In Trello, filter by **Parallel path** to see work that can overlap after its own prerequisites clear. Check Ready for work you can claim today.

```mermaid
flowchart TD
    A["FT-01 Approved handoff wording"] --> D["FT-04 Flag a fault"]
    B["FT-02 Serial lookup"] --> D
    C["FT-03 Slot catalog"] --> D
    C --> M["FT-13 Measure inventory speed"]
    D --> E["FT-05 Confirm removal"]
    E --> F["FT-06 Receive once"]
    F --> G["FT-07 Customer history"]
    F --> H["FT-08 Repair and retest"]
    G --> I["FT-09 Approve release"]
    H --> I
    I --> J["FT-10 Reinstall"]
    J --> K["FT-11 Race for one slot"]
    K --> L["FT-12 Restart demo"]
    L --> N["FT-14 Shipment exceptions"]
    L --> O["FT-15 Identity and recovery"]
    L --> P["FT-16 Repair metrics"]
    P --> Q["FT-17 Compare predictions"]
```

Each arrow requires evidence from the preceding card. A card with multiple incoming arrows needs all of them. A milestone closes when its cards are Verified or Released and the team demonstrates the outcome. Individual branches can begin as soon as their own requirements clear.

| Milestone | Work order | Demo |
|---|---|---|
| M1 • Locate GPUs | FT-01 through FT-03 passed verification. | Scan G-104, show an empty Acme position and explain exactly when its old slot opens. |
| M2 • Track handoffs | After FT-01, FT-02 and FT-03, complete FT-04, then FT-05, then FT-06. FT-07 follows receipt. | Show one work order after a repeat scan and a private customer timeline. |
| M3 • Repair and return | FT-07 and FT-08 can overlap after FT-06. Both must pass before FT-09. Then do FT-10 followed by FT-11. | Demonstrate a passing retest and one successful claim on the last Acme slot. |
| M4 • Prove the demo | FT-12 follows FT-11. FT-13 can begin after FT-03 if capacity permits. | Show restart persistence and a measured query on 10,000 GPUs. Neither result blocks the other. |
| M5 • Prepare the pilot | FT-14 and FT-15 can run together after FT-12 and their product decisions. | Reconcile a mismatch and prove access and recovery on synthetic data. |
| M6 • Estimate repair time | FT-16 can start alongside M5 after FT-12. FT-17 waits for FT-16 and appropriate data. | Compare the estimate against the measured median. |

Agree on one writer for each shared file before starting. Separate implementation and test fixtures can proceed concurrently. Integrate shared edits in sequence and rerun the combined checks. Use an isolated database for the FT-13 benchmark and a separate restore target for FT-15.

## Sprint 1

**Goal.** A worker can scan G-104, identify its current slot and show where another Acme card could go. FT-01 settled the handoff. FT-02 and FT-03 passed integration checks. Billy owns app/main.py, app/templates/inventory.html and app/static/inventory.css for FT-02. Billy owns app/database.py, SQL and migration checks for FT-03. Integrate changes to the shared inventory query in sequence.

The original 10-hour capacity estimate included three hours for integration and review. [RUN.md](RUN.md) records actual evidence. FT-04 is ready for the next sprint. FT-13 is an optional parallel benchmark for Sprint 4.

For review, scan G-104 and an unknown serial, compare the two customers, and upgrade a disposable copy with a saved note. Use the [test commands](RUNBOOK.md) and attach the results. FT-03 includes an API or page read of empty positions so the demo is visible.

## Proposed follow-up sprints

| Label | Demo | Tickets |
|---|---|---|
| Sprint 2 | Show one removal, one warehouse order and one public receipt after a repeat scan. | FT-04 to FT-07 |
| Sprint 3 | Block a failed repair, pass a retest and reinstall for the original customer. | FT-08 to FT-11 |
| Sprint 4 | Rehearse the interview and measure a scoped inventory query. | FT-12 and FT-13 |
| Pilot | Investigate mismatches and prove access and recovery before real use. | FT-14 and FT-15 |
| Later | Measure repair time, then evaluate an estimate against the median. | FT-16 and FT-17 |

## Cards

### FT-01 Prove the first handoff on paper

Sprint 1 · Verified

[Open FT-01 in Trello](https://trello.com/c/U0rzbg6G)

- Owner: Billy
- Spec: W1, W3
- Depends on: None
- Milestone: M1 • Locate GPUs
- Work order: Billy approved the vacancy rule and all three handoff messages. See [decisions 002 and 003](DECISIONS.md).
- Unblocks: FT-04
- Blocker: None

#### Outcome
Billy confirmed that Acme's Dallas T-07 slot 3 stays occupied until the technician confirms physical removal. Billy approved the three customer entries below.

#### Check
Verified paper walkthrough for G-104. All rows retain Acme as the customer. The example counts only work orders for this handoff.

| Event | Acme slot 3 | Custodian | Orders | Acme timeline entry |
|---|---|---|---|---|
| Flag a fault | G-104 | Site technician | 0 | Issue reported |
| Confirm physical removal | Open | Site technician | 0 | No new entry |
| Confirm dispatch | Open unless reused | Transport team | 0 | On the way to the warehouse |
| Receive at warehouse | Open unless reused | Warehouse team | 1 | Received at the warehouse |
| Scan the same receipt again | Unchanged | Warehouse team | 1 | No new entry |

A retry with the original request ID returns the saved result. A second receipt with a fresh ID returns 409. Neither scan changes the slot or creates another order.

#### Preserve
The original customer stays Acme.

### FT-02 Find a GPU by scanning its serial

Sprint 1 · Verified

[Open FT-02 in Trello](https://trello.com/c/7ZoAWN8B)

- Owner: Billy
- Spec: S2, U1
- Depends on: None
- Milestone: M1 • Locate GPUs
- Work order: Work with FT-03 on separate changes. Own the serial field, CSS and lookup behavior. Agree on the query result fields before integration.
- Unblocks: FT-04
- Blocker: None

#### Outcome
Give staff a keyboard-friendly serial lookup on the inventory page.

#### Check
Find G-104 with Enter. Show Acme and Dallas T-07 slot 3. Try an unknown serial, clear the result and scan again.

#### Preserve
Preserve the full inventory, customer filters and existing note API.

### FT-03 List real slots and preserve installed GPUs

Sprint 1 · Verified

[Open FT-03 in Trello](https://trello.com/c/2nPhtHWT)

- Owner: Billy
- Spec: R1, W3
- Depends on: None
- Milestone: M1 • Locate GPUs
- Work order: Work with FT-02 on the slot catalog and database tests. Keep the inventory response stable. Coordinate the shared query with FT-02.
- Unblocks: FT-04, FT-13
- Blocker: None

#### Outcome
Seed vacant positions and a second Acme site. Migrate installed cards on disposable databases.

#### Check
Upgrade a copy with a saved note and start a fresh database twice. Confirm one G-104, its note, an empty Acme slot and separate Birch capacity.

#### Preserve
Keep both customers’ Dallas T-07 slot 3 records distinct.

### FT-04 Flag G-104 without freeing its slot

Sprint 2 · Ready

[Open FT-04 in Trello](https://trello.com/c/UUPtNRnZ)

- Owner: Billy
- Spec: W1, W3
- Depends on: FT-01, FT-02, FT-03
- Milestone: M2 • Track handoffs
- Work order: All three prerequisites passed verification. Then implement flagging before removal. FT-13 can measure inventory separately.
- Unblocks: FT-05
- Blocker: None

#### Outcome
Add the flag action to the staff detail screen. Save the symptom and dated event.

#### Check
Flag G-104 and reload. The public milestone is "Issue reported". Its slot stays occupied. A second flag conflicts. A failed event write rolls back the flag.

#### Preserve
Keep the note and original customer intact.

### FT-05 Record physical removal and dispatch

Sprint 2 · Backlog

[Open FT-05 in Trello](https://trello.com/c/fa9EM3oL)

- Owner: Billy
- Spec: W1, W3
- Depends on: FT-04
- Milestone: M2 • Track handoffs
- Work order: Wait for the flag behavior. Test the approved removal rule before enabling warehouse scans.
- Unblocks: FT-06
- Blocker: Verify FT-04.

#### Outcome
Confirm the serial and source slot. Free the slot at physical removal. Publish "On the way to the warehouse" at dispatch.

#### Check
Remove G-104. Verify the slot is free once and the actor and prior placement are in history. Reject a stale scan.

#### Preserve
A flag alone keeps the slot occupied.

### FT-06 Receive one shipment at the warehouse

Sprint 2 · Backlog

[Open FT-06 in Trello](https://trello.com/c/JGeNEY74)

- Owner: Billy
- Spec: W1, U1, W3
- Depends on: FT-05
- Milestone: M2 • Track handoffs
- Work order: Wait for the dispatch record. Prove duplicate scans open one order before customer history or repairs use that order.
- Unblocks: FT-07, FT-08
- Blocker: Verify FT-05.

#### Outcome
Record the bench and first receipt, then publish "Received at the warehouse" once.

#### Check
Receive at B-02. Replay the same request after a timeout. A different duplicate returns 409. Confirm one order and one receipt event. Reject a mismatched serial.

#### Preserve
Keep the original customer and previous installation history.

### FT-07 Show Acme the dated handoff

Sprint 2 · Backlog

[Open FT-07 in Trello](https://trello.com/c/CQlnw3wI)

- Owner: Billy
- Spec: W3, U1
- Depends on: FT-06
- Milestone: M2 • Track handoffs
- Work order: Work alongside FT-08 once receipt is verified. Own the public timeline. Agree on shared event fields and coordinate app/main.py edits.
- Unblocks: FT-09
- Blocker: Verify FT-06.

#### Outcome
Show the three dated messages from [decision 003](DECISIONS.md) on a read-only customer timeline. Project public fields on the server.

#### Check
Compare staff and Acme after receipt. Verify G-106 returns 404, edits return 403 and no internal text appears in HTML or JSON.

#### Preserve
Preserve the staff history and customer inventory filter.

### FT-08 Record a repair and test attempt

Sprint 3 · Backlog

[Open FT-08 in Trello](https://trello.com/c/sq6HX63u)

- Owner: Billy
- Spec: W2, W3
- Depends on: FT-06
- Milestone: M3 • Repair and return
- Work order: Work alongside FT-07 once receipt is verified and the test is agreed. Own the work order and test results. Coordinate app/main.py edits with FT-07.
- Unblocks: FT-09
- Blocker: Verify FT-06. Agree on the required test.

#### Outcome
Open the work order from the warehouse queue. Record the diagnosis, repair revision and each test.

#### Check
Fail a cooling test, repair the fan, then pass. Refresh and see both results in order. The first failure keeps the job open.

#### Preserve
Keep raw results and notes internal.

### FT-09 Release a tested card to Acme

Sprint 3 · Backlog

[Open FT-09 in Trello](https://trello.com/c/gGgu8ixo)

- Owner: Billy
- Spec: W2, W3
- Depends on: FT-08, FT-07
- Milestone: M3 • Repair and return
- Work order: Wait for both the customer timeline and repair results. Confirm the release approver before enabling dispatch.
- Unblocks: FT-10
- Blocker: Verify FT-08, FT-07. Confirm who approves release.

#### Outcome
Validate the latest test for the current repair, approve a summary and dispatch the serial back to Acme.

#### Check
Block a missing test, a failure and an outdated pass. Allow a new pass and publish the approved summary once.

#### Preserve
Keep the public history scoped to Acme.

### FT-10 Reinstall G-104 in an open Acme slot

Sprint 3 · Backlog

[Open FT-10 in Trello](https://trello.com/c/3RhyEV8q)

- Owner: Billy
- Spec: R1, W2, W3
- Depends on: FT-09
- Milestone: M3 • Repair and return
- Work order: Wait for release and return custody. Prove a valid cross-site install before testing simultaneous installs.
- Unblocks: FT-11
- Blocker: Verify FT-09.

#### Outcome
Confirm site arrival. Hold the GPU if no slot is available. List eligible slots and save installation with job closure.

#### Check
Reject an occupied slot and an empty Birch slot. Install in Acme Austin T-12 slot 5. Verify one closed order and preserved history.

#### Preserve
Keep Acme as the original customer even across sites.

### FT-11 Race two technicians for one slot

Sprint 3 · Backlog

[Open FT-11 in Trello](https://trello.com/c/5l7oFKCm)

- Owner: Billy
- Spec: R1, W3
- Depends on: FT-10
- Milestone: M3 • Repair and return
- Work order: Wait for the installation transaction. Exercise it with two independent connections before the restart demo.
- Unblocks: FT-12
- Blocker: Verify FT-10.

#### Outcome
Use two PostgreSQL connections and different Acme GPUs on the disposable test database.

#### Check
Run simultaneous claims. One wins, the other returns 409. Compare job, event and placement totals for both GPUs. Retry the winning request safely.

#### Preserve
Preserve the losing card’s state and customer.

### FT-12 Rehearse the interview after a restart

Sprint 4 · Backlog

[Open FT-12 in Trello](https://trello.com/c/lZ5BxjrA)

- Owner: Billy
- Spec: S1, S2, W1, W2, W3, R1
- Depends on: FT-11
- Milestone: M4 • Prove the demo
- Work order: Wait for the slot race proof. FT-13 can run independently. Use a separate database for performance fixtures and coordinate docs/RUN.md edits.
- Unblocks: FT-14, FT-15, FT-16
- Blocker: Verify FT-11.

#### Outcome
Run the full lifecycle on synthetic data. Document one API call, its database effect and one rejection.

#### Check
Run the Compose tests, restart app and db, compare staff and customer timelines and demonstrate an invalid action. Record the results in RUN.md.

#### Preserve
Keep the original note test and split disposable data from demo data.

### FT-13 Measure inventory lookup at larger volume

Sprint 4 · Ready

[Open FT-13 in Trello](https://trello.com/c/5GZsa4v5)

- Owner: Billy
- Spec: S1, W3
- Depends on: FT-03
- Milestone: M4 • Prove the demo
- Work order: After FT-03, this can run alongside the handoff, repair or demo work if capacity allows. Reserve the scoped query edits and use an isolated database. No lifecycle ticket waits on this benchmark.
- Unblocks: None
- Blocker: None

#### Outcome
Generate synthetic rows only in the disposable database. Measure a bounded customer inventory page.

#### Check
Record the row count, filter, page size, EXPLAIN ANALYZE and timings with and without the proposed index. Check the next page for skipped rows.

#### Preserve
Preserve per-customer scope and ordering.

### FT-14 Resolve a shipment that needs investigation

Pilot · Backlog

[Open FT-14 in Trello](https://trello.com/c/cnxJy782)

- Owner: Billy
- Spec: W1, W2
- Depends on: FT-12
- Milestone: M5 • Prepare the pilot
- Work order: After FT-12 and the irreparable-GPU decision, work alongside FT-15 and FT-16. Own the exception queue and coordinate app/main.py edits.
- Unblocks: None
- Blocker: Verify FT-12. Agree on the outcome for an irreparable GPU.

#### Outcome
Give the lead a queue for mismatches, delayed transfers and cards awaiting customer instructions.

#### Check
Show an unknown arrival, assign a reviewer and record a dated resolution. Keep the expected serial in transit until reconciled.

#### Preserve
No reassignment or silent retirement.

### FT-15 Check identity and recovery before a pilot

Pilot · Backlog

[Open FT-15 in Trello](https://trello.com/c/0SXsyRM6)

- Owner: Billy
- Spec: W3, S1
- Depends on: FT-12
- Milestone: M5 • Prepare the pilot
- Work order: After FT-12 and pilot scope approval, work alongside FT-14 and FT-16. Own identity and restore checks. Use an isolated restore target and coordinate app/main.py edits.
- Unblocks: None
- Blocker: Verify FT-12. Confirm pilot scope before enabling real identities.

#### Outcome
Define staff and customer access for a pilot and rehearse recovery on isolated synthetic copies.

#### Check
Demonstrate that changing a role header cannot grant access in pilot mode. Restore a disposable copy and reconcile placements and events.

#### Preserve
Keep the interview simulation local and separate.

### FT-16 Report repair times and open work

Later · Backlog

[Open FT-16 in Trello](https://trello.com/c/y1jnl85j)

- Owner: Billy
- Spec: W2, W3
- Depends on: FT-12
- Milestone: M6 • Estimate repair time
- Work order: After FT-12, work alongside FT-14 and FT-15. Own the reporting query and fixtures. Coordinate app/main.py edits and publish metric definitions before FT-17.
- Unblocks: FT-17
- Blocker: Verify FT-12.

#### Outcome
Measure receipt to release, open order age and repeat repairs on dated histories.

#### Check
Check a hand-calculated fixture with one open job, one closed job and one repeat. Separate overdue work from completed work.

#### Preserve
Keep raw notes and other customers’ records private.

### FT-17 Compare an ML estimate with a historical median

Later · Backlog

[Open FT-17 in Trello](https://trello.com/c/A2prBZqe)

- Owner: Billy
- Spec: W2, W3
- Depends on: FT-16
- Milestone: M6 • Estimate repair time
- Work order: Wait for the measured baseline from FT-16. FT-14 and FT-15 can continue separately. Keep accuracy claims on hold until approved outcomes are available.
- Unblocks: None
- Blocker: Verify FT-16. Real accuracy requires enough approved historical outcomes.

#### Outcome
Estimate receipt-to-release hours using only inputs available on arrival. Start with the median by model and symptom.

#### Check
Use a later time window for evaluation. Compare absolute error, document missing outcomes and let staff decide whether to share an estimate.

#### Preserve
A prediction cannot release a GPU or alter a work order.
