# Fleet Test project plan

**Review draft.** A warehouse worker scans one GPU. A site technician can tell where it went. Its customer can see when it will be ready and what happened, without seeing another company's equipment. Start with [the workflow map](WORKFLOWS.png) or zoom into the [editable SVG](WORKFLOWS.svg).

![Proposed service cycle for Acme GPU G-104](WORKFLOWS.png)

## Where the project stands

Today the staff page lists G-104 and G-106. FastAPI reads one card and lets staff save an internal note in PostgreSQL. The simulated Acme role sees its own installation details. The app runs locally on [port 8001](http://127.0.0.1:8001/). [Run evidence](RUN.md) covers that setup.

Billy confirmed the placement rules for the future workflow. The same serial returns to the original customer and can use **any open slot assigned to that customer**. Acme can use another tower or site. Birch can never take G-104. The example destination below is proposed synthetic data. A fault flag keeps the slot occupied until a technician confirms physical removal. Billy approved the three [handoff messages](DECISIONS.md) for flag, dispatch and receipt. Other workflow steps remain proposals.

## The first story to demonstrate

Acme reports a cooling issue on G-104. A site technician sees it in Dallas T-07 slot 3. The technician flags the card and later scans it out. Someone else fills slot 3. The warehouse scans G-104 twice. Only one work order opens. The first cooling test fails. The worker replaces the fan, records a passing test and releases the card. A technician tries a Birch slot and sees a conflict. They choose Acme's open Austin T-12 slot 5 and refresh. Acme sees "Fan replaced. Cooling test passed." Staff can explain every handoff.

The biggest risk is a mismatch between the physical handoff and the database. If flagging a card frees a slot, the system can send someone to an occupied slot. If receipt frees it, the site loses capacity during transit. Billy chose confirmed physical removal in [decision 002](DECISIONS.md). Track the person or team responsible until the next scan.

## What each person opens

| Person | First screen | Decision or action | Evidence of success |
|---|---|---|---|
| Inventory coordinator | Search by serial, customer, site, tower and state | Locate a card, inspect custody, open a tower or investigate a stale transfer | The card record and tower agree after refresh. |
| Site technician | Tower with open and occupied slots | Flag, remove, dispatch, accept a return and install | The slot count changes once per physical move. |
| Warehouse worker | Scan field and queues for arrivals, repair, test and release | Confirm serial and expected origin, record a bench and next task | A repeat scan points to the existing job. |
| Repair technician | Work order with symptom, attempts and test history | Diagnose, record work, retest and sign off | A failed result blocks release until the latest required test passes. |
| Customer | Their inventory and a dated service timeline | Follow progress and read an approved summary | Acme can see G-104. G-106 and staff notes stay private. |
| Operations lead, later | Exceptions and aging work | Assign unresolved cases and reconcile missing stock | Each case has an owner, a reason and a next check date. |

Use one responsive interface. Start with a keyboard or a scanner that enters text. Put the serial, customer, current placement and next permitted action above the history. After a scan, show the previous and new states. Keep a manual entry option. For a customer, show the latest public update and next step first. Explain that local role selection simulates an identity.

## Proposed operating workflow

| Step and responsible person | What the system records | What can go wrong |
|---|---|---|
| Register inventory. Coordinator | Match a serial to its customer, model and a real slot. Start with synthetic fixtures. Later, preview batch imports and reconcile against a site count. | Reject duplicate serials and invalid slots. Set aside unknown arrivals for investigation. |
| Flag. Site technician | Record the symptom, time and actor. The installed GPU occupies its slot. | Cancel a false alarm before removal, with a reason. Keep both events. |
| Remove and transfer. Site technician | Scan serial and source slot. Free the slot on removal. For the first demo combine removal and dispatch into one confirmed handoff. Record the destination and carrier or responsible team. | A stale scan keeps the old record. Later, separate on-site staging from dispatch if a card can wait for pickup. |
| Receive. Warehouse | Match the inbound serial, record custody and bench, and open one work order. | A retry replays its receipt. A different second receipt conflicts. Quarantine mismatches and leave the expected card in transit. |
| Refurbish and test. Repair technician | Record diagnosis, work, ordered test attempts, pass or fail and an internal note. | A failure requires more work and a new test. A missing test blocks release. Hold irreparable cards pending customer instructions. |
| Release and return. Warehouse | Approve a plain-language summary, validate the latest test, then dispatch to the original customer. Track the return shipment separately from the outbound journey. | A new repair invalidates a previous pass. A delayed transfer stays visible in the queue. |
| Reinstall. Site technician | Confirm the returned serial and scan an open slot for the original customer. Record installation and close the job together. | If no slot is free, record site custody and wait. On conflict, refresh choices. Never change the customer to make the move work. |
| Follow up. Coordinator | Review time out of service, repeated issues and handoff delays. Reopen a new service cycle for a later failure. | For a disputed move, record a correction with a reason and preserve the original event. |

A later intake flow should cover new spare cards before installation. Record the customer, purchase reference, model and bin. Reserve a compatible destination only when real operations require it. A retirement request needs the original customer's recorded decision, an audit reference and a final inventory count. Keep ownership in history. Never quietly substitute another serial.

## One API for the floor and the customer

The browser sends a serial and a requested action. The server resolves the actor, checks the role and customer, validates the current state, and commits the update and event in PostgreSQL. The browser reads the result again after refresh. [Database design](ARCHITECTURE.md) explains the transaction.

| Interface | Contract for review |
|---|---|
| Existing reads and note | GET /, GET /api/gpus/{serial}, PUT /api/gpus/{serial}/note. Staff can edit a private note. |
| Inventory and slots | GET /api/gpus with bounded filters and a cursor. GET /api/slots for known open locations. Derive the allowed customer from the selected GPU and actor. |
| Physical moves | POST /api/gpus/{serial}/{action} for flag, remove, receive, release, dispatch and install. Validate an explicit action list. Return the new state and event ID. |
| Work order | POST /api/work-orders/{id}/repairs and /tests. Preserve each attempt. Expose a queue by job state and age. |
| Customer history | GET /api/gpus/{serial}/history. Return only approved dates, milestones and summary for that customer. Scope lists, counts, detail and exports consistently. |

Example for the proposed receipt. The worker sends POST /api/gpus/G-104/receive with bench B-02, expected GPU version 4 and a unique request ID. A success returns 201, order WO-218 and version 5. A dropped connection followed by the same request returns the saved response. A new receipt for that same delivery returns 409. A bad input returns 422. Show a helpful reason and keep the worker's scan available. [SPEC.md](SPEC.md) covers access checks.

## Delivery order

These are review milestones. Estimate them after the walkthrough.

| Milestone | What Billy demonstrates | Evidence to collect before proceeding |
|---|---|---|
| 0. Inventory, verified | Open G-104, save a note and compare the Acme response. | [Run log](RUN.md) includes restart and customer checks. |
| 1. First complete handoff | Flag, remove and receive G-104. Refresh the tower, queue and Acme timeline. | A second flag leaves placement intact. Removal frees one slot. Retrying receipt creates one job. Birch stays private. |
| 2. Full interview demo | Fail a test, repair, pass, release, dispatch and reinstall for Acme in a different free slot. | Reject early release, another customer and a concurrent slot claim. Compare the timeline with saved rows after restart. |
| 3. Local release check | Start with a clean disposable database, rehearse the story and repeat it after a restart. | Follow [the runbook](RUNBOOK.md), run pytest, verify history and isolation, test rollback on a failed event write and measure a bounded inventory query. Record data size and query plan. |
| 4. Operations pilot | Add reconciliation, transport exceptions, spare stock, role assignments, summary approval and a customer portal. | A lead can resolve a mismatch, find overdue work and account for every serial. Require real identities, access reviews, backup restore proof and monitoring before real customer use. |
| 5. Planning and prediction | Compare a parts or workload estimate with a simple rule. | Operations reviews measured errors and costs before anyone acts on an estimate. |

For the first milestone, simulate the outbound trip with one scan at each end. Defer carrier integration and hardware telemetry first because both need outside systems. Then defer full parts purchasing and cost accounting. Staff lose automatic tracking and margin reports, but can still explain one card. Defer predictive maintenance until the project has trustworthy outcomes.

## What to measure before adding machine learning

Start with PostgreSQL reports. Count installed and open slots per tower, show overdue transfers by last handoff, and report median and 90th percentile turnaround by model. Measure removal to reinstallation for completed jobs. Show the age and count of open jobs separately so long waits stay visible. Track the fraction of cards passing their first completed test and returns for the same issue within 30 days of reinstallation. Include only cards with a full follow-up window in that last rate.

| Question | Start here | Later experiment and decision |
|---|---|---|
| How long will this job take? | At receipt, display the historical median days to release for the model and symptom. Fall back to the fleet median when samples are sparse. | Try a local regression model using only information known at receipt. Compare median absolute error and late estimates by model. A planner reviews the estimate before sharing it. |
| How many benches or spare fans will we need next week? | Compare last week's arrivals and parts usage with a trailing four-week average. | Forecast weekly counts by site and part once usage is tracked. Compare absolute error and shortage days with the stronger baseline. A buyer approves purchases. |
| Which installed cards deserve an inspection? | List repeated failures by serial and model. | With dated telemetry and service outcomes, estimate the chance of unscheduled removal within 30 days. Track confirmed issues among the number of cards staff can inspect each week and missed failures. Staff decide whether to flag a card. |

**First experiment.** Predict repair duration at warehouse receipt. Define the label as hours until release. Exclude future test results, final notes and actual completion dates from inputs. Track outstanding and irreparable jobs separately so missing release times are visible. Split by time, keep each work order in one evaluation group and report errors by customer and model. Train locally on approved data only. Synthetic examples can exercise the code, but they cannot establish business accuracy.

Record the training cutoff, feature list, baseline, model version, predictions and eventual outcomes. Run predictions privately alongside the baseline. Agree on a minimum useful improvement and an error limit with warehouse staff before the trial. If the model misses either, keep the baseline. Check for changes in model mix and error, and keep a switch to return to the baseline. Predictions cannot change ownership, waive a test or authorize installation.

## How to work as a team

Billy acts as product owner during review and developer during implementation. A warehouse representative validates scans, a site technician validates placement, and a customer representative checks the wording and privacy of the timeline. These are simulated perspectives for practice. The main chat coordinates shared files. Assign one writer per change and ask someone else to reproduce the acceptance example.

Use [the numbered backlog](TICKETS.md) for scope and dependencies. The [system overview](SYSTEM.md) links the roles to the API. The [receiving screen](UI.md) shows the worker's first scan. At standup, report what changed, what you can show next and what blocks it. At the demo, show the live example and one rejected action. At the retrospective, pick one improvement to try next time.

For every change, check the agreed example and an existing behavior, run the affected tests and record evidence. For a move, verify rollback, replay and customer scope. For a migration, run it against both seeded and empty disposable databases and verify recovery. For a user interface change, check keyboard operation, narrow screens and clear error messages. An independent reviewer should be able to follow the runbook and reproduce the result.

## Review order

Review the handoff in FT-01. Then confirm the test and release criteria and the customer summary before starting those cards. The owner and return-slot rule is recorded in [decision 001](DECISIONS.md).
