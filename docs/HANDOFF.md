# Milestone 2 handoff

**Milestone 2 passed locally on M2.** [FT-04](https://trello.com/c/UUPtNRnZ), [FT-05](https://trello.com/c/fa9EM3oL), [FT-06](https://trello.com/c/JGeNEY74), [FT-07](https://trello.com/c/CQlnw3wI) cover the site, receipt and customer history. Stop at the [three-minute demo](DEMO.md). See [run evidence](RUN.md) and [the backlog](TICKETS.md). Billy approved [decision 003](DECISIONS.md) across all four tickets.

## Resume

Run `git status -sb -uall` and `git log -1 --oneline`. FT-04 through FT-07 are committed on M2. Check the M2 pull request for hosted test results before merging.

- Application edits cover `app/main.py`, `app/static/inventory.css`, `app/static/service.js` and `app/templates/inventory.html`.
- New files include `app/receiving.py`, `app/templates/receiving.html`, `app/templates/history.html`, `db/migrations/004_receiving.sql`, `tests/test_receiving.py`, `tests/test_history.py` and `docs/DEMO.md`.
- Updated docs include ARCHITECTURE, UI, HANDOFF and RUN. Preserve the prior UI skill notes and the PR workflow. See [local checks](RUNBOOK.md#pull-request-checks). Hosted checks need a PR.

For a visual review in a new Codex chat, try `$ui-unslop Audit the G-104 lookup at phone width. Report findings only.` The [UI skill](../.agents/skills/ui-unslop/SKILL.md) covers screens. Use `$unslop` for prose.

## Local demo

Use [the saved order](http://127.0.0.1:8016/receiving?serial=G-104) and [Acme history](http://127.0.0.1:8016/gpus/G-104/history) while the disposable service runs. G-104 reached version 3 on dispatch. Receipt at B-02 returned 201 with work order 1 and version 4. Same-ID replay preserved the original result. A fresh ID returned 409. SQL showed four staff events and one order. The regular app on [port 8001](http://127.0.0.1:8001/) uses its original volume. At the check, G-104 was in transit there. Use the separate demo project for rehearsal.

- Publish "Issue reported", "On the way to the warehouse" and "Received at the warehouse" once each with dates. Staff notes stay private. A receipt replay must keep the original order and dates. See the [walkthrough](TICKETS.md#ft-01-prove-the-first-handoff-on-paper).

The customer view selects the original customer on the server and exposes only serial, status and dated milestones. The demo uses simulated identities and one Dallas warehouse. Run the [isolated tests](DEMO.md) to check rollback, concurrency and customer isolation. Token counts were unavailable.

## Next step

On `M3`, FT-08 and FT-09 passed [local checks](RUN.md). Billy chose the simulated Warehouse QA lead for [release](DECISIONS.md#005-warehouse-qa-lead-approves-return-dispatch). FT-07 was in review on Trello. Its history and isolation tests passed locally. Next is FT-10 after Billy tries the return. Keep the current customer and order until installation in a vacant slot belonging to that customer.

The [migration](../db/migrations/005_test_runs.sql) adds private repairs and cooling attempts to the existing order. [Staff routes](../app/main.py#L315) feed the [queue and bench forms](../app/templates/work_order.html). The shared layout, receiving link, service script and inventory CSS connect those forms to the app. [Repair tests](../tests/test_repair.py) cover customer privacy, retries, closed orders and competing submissions.

[G-104](http://127.0.0.1:32772/work-orders/2) has a current pass in the local preview. Choose **Review as Warehouse QA lead**, **Approve summary**, then **Dispatch to Acme**. Open [Acme history](http://127.0.0.1:32772/gpus/G-104/history) to see one approved update. Find a new port with `docker compose -p fleet-m3-ft08-f2b904 port app 8000`.

The [QA migration](../db/migrations/006_release.sql) links an approval to a test. [Return handling](../app/release.py) checks the latest evidence under lock and writes custody and the dated event in one transaction. The work order, inventory and history templates show the result. [FT-09 checks](../tests/test_release.py) exercise concurrent release, privacy and restart. Review question for FT-10: can a conflicting installation leave a closed job or a second occupant?

The repo includes [ICM Architect](../.agents/skills/icm-architect/SKILL.md). Use `$icm-architect` for a requested workspace audit.

The [system map](map/AGENTS.md) covers the running demo through warehouse receipt and customer history. See the [walkthrough results](map/check.md). The Git ignore exception exposes the existing [build skill](../.agents/skills/build/SKILL.md) for inclusion with these local changes.

The UI refresh shares [navigation and scanning](../app/templates/layout.html) across the inventory and receiving screens. Select a staff serial to open its next action. In the Staff demo menu, choose Acme demo and select G-104 to see the customer timeline. The isolated preview project `fleet-ui-c3d180` received G-104 at B-02. For a fresh scan in the usual demo, follow the [runbook](RUNBOOK.md) to rebuild the app and check the current GPU status first.
