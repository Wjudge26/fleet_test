# Milestone 2 handoff

**Paused after FT-05 on M2.** [FT-04](https://trello.com/c/UUPtNRnZ) and [FT-05](https://trello.com/c/fa9EM3oL) passed local checks. Start with [FT-06](https://trello.com/c/JGeNEY74) when Billy resumes. Verify receiving before [FT-07](https://trello.com/c/CQlnw3wI) and the full Milestone 2 demo. See [run evidence](RUN.md) and [the backlog](TICKETS.md).

## Resume

Run `git status -sb -uall` and `git log -1 --oneline`. M2 includes Sprint 1, the PR workflow and the FT-04 and FT-05 handoff. Preserve newer local work.

- Modified files include `app/main.py`, `app/templates/inventory.html`, `docs/RUN.md` and `docs/HANDOFF.md`.
- New files include `app/static/service.js`, `db/migrations/003_service_events.sql`, `db/migrations/003_transit.sql`, `tests/test_handoff.py`.
- Migrations run in filename order. The first 003 adds versioned events. The second adds transit and retains off-tower GPUs in the inventory view. Keep both before 004.

## Pull request checks

The [PR workflow](../.github/workflows/ci.yml) and [runbook instructions](RUNBOOK.md#pull-request-checks) are in `14ff139`. The workflow targets main and M2. The local smoke check passed with the nine M2 tests. A hosted PR run and a follow-up commit still need verification. See [RUN.md](RUN.md).

## Site demo

1. Open [G-104](http://127.0.0.1:8001/?serial=G-104) as demo staff. Enter a cooling symptom and choose Flag GPU. Refresh. Acme still occupies Dallas T-07 slot 3. Staff see the symptom, actor and time.
2. Check the serial, source and Dallas warehouse destination. Confirm physical removal. Open slots now includes slot 3. G-104 remains searchable under site custody.
3. Look up G-104 again and confirm dispatch. Show the transport team and the three dated staff events. Explain that each action locks G-104 and commits the version and event together. A retry reads the original result even if another GPU has taken the slot.

## Decisions and evidence

- Publish "Issue reported", "On the way to the warehouse" and "Received at the warehouse" once each with dates. Staff notes stay private. A receipt replay must keep the original order and dates. See the [walkthrough](TICKETS.md#ft-01-prove-the-first-handoff-on-paper).

Billy reconfirmed [decision 003](DECISIONS.md) for all cards. The staff history stores the first two milestones. Removal has no public entry. FT-07 owns the customer history. The local demo uses a single Dallas warehouse and simulated staff identity.

`docker compose run --build --rm --pull never tests` passed nine cases on disposable PostgreSQL. Forced history failures rolled back the flag and removal. After G-200 took slot 3, replay returned the original result and a fresh duplicate returned 409. The browser walkthrough and SQL checks used a temporary test schema. The test services are stopped. The regular app runs on http://127.0.0.1:8001 with its original volume. G-104 was in service at the checkpoint.

## Next example

Use disposable data to dispatch G-104, then receive at B-02. Expect one 201 with an order ID and version. Replay the same request ID and compare the original date and job. A fresh duplicate must return 409. Check the actual version after dispatch before coding the receipt. Review question for FT-06: Can a lost response and a second scan create two orders or change the first receipt date?
