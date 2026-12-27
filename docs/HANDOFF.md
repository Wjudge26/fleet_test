# Milestone 2 handoff

**Paused before FT-04.** Billy is moving this work to a new main chat in the same Fleet Test checkout. The [Trello board](https://trello.com/b/OeLd7RBF/fleet-test) holds the approved tickets, task checklists and live progress. Use the existing cards [FT-04](https://trello.com/c/UUPtNRnZ) · [FT-05](https://trello.com/c/fa9EM3oL) · [FT-06](https://trello.com/c/JGeNEY74) · [FT-07](https://trello.com/c/CQlnw3wI). See [the local backlog](TICKETS.md) for the dependency diagram. Start with FT-04 when Billy requests implementation.

## Resume in a fresh chat

Use the main chat as the feature lead. The optional project_lead profile can only plan and cannot delegate. Start with `$resume`. Read [AGENTS.md](../AGENTS.md), [PROJECT.md](../PROJECT.md) and the latest [run evidence](RUN.md). Compare `git status -sb -uall` and `git log -1 --oneline` with this checkpoint before editing. Read the actual Trello acceptance criteria when Billy authorizes Trello access. A stale local status needs reconciliation.

At handoff, main is one commit ahead of origin/main at `b64bfc6`. **The Sprint 1 changes are uncommitted.** Open the same local folder to keep them. A branch or worktree created from HEAD alone lacks the inventory upgrade. For an isolated worktree, first save the intended work in a reviewed local commit. Leave the unrelated editor settings and private .env out. Preserve any newer work.

- Modified code and seed files: `app/database.py`, `app/main.py`, `app/static/inventory.css`, `app/templates/inventory.html`, `db/seed.sql`.
- Untracked sprint files: `db/migrations/002_slots.sql`, `tests/test_lookup.py` and `tests/test_placement.py`. Include all three in any checkpoint.
- Modified project docs: ARCHITECTURE, DECISIONS, HANDOFF, PLAN, PRD, RUN, RUNBOOK, SKILLS, SPEC, SYSTEM and TICKETS under docs/, plus the WORKFLOWS.svg and WORKFLOWS.png map.

## What carries forward

FT-01, FT-02 and FT-03 are Verified. FT-01 was a paper example. Serial lookup and the slot catalog run locally. FT-04 is Ready. FT-05 through FT-07 await their predecessors. FT-13 is a separate performance benchmark outside M2. Keep repair, installation and ML outside this handoff.

- [Decisions 001 through 003](DECISIONS.md) and [W1, W3 and W3a](SPEC.md) govern the handoff. The same GPU belongs to its original customer across sites. Flagging keeps its slot occupied. Confirmed physical removal frees it. Dispatch publishes the transit message.
- Publish "Issue reported", "On the way to the warehouse" and "Received at the warehouse" once each with dates. Staff notes stay private. A receipt replay must keep the original order and dates. See the [walkthrough](TICKETS.md#ft-01-prove-the-first-handoff-on-paper).
- [Migration 002](../db/migrations/002_slots.sql) requires every installed card to have a slot. The inventory view uses an inner join. When FT-05 comes up, check that a removed card can still be found and retains its history. Keep migration 002 intact.
- The previous trial used all four delegated assignments once. Billy can authorize a new budget in the new chat. Otherwise work inline. Keep one writer per shared file. Keep the run log and handoff with the lead. Save actual timings and available token figures. Token figures were unavailable in the previous run.

## Local verification and demo

At handoff, `docker compose ps --all` showed the app running on 127.0.0.1:8001 and PostgreSQL healthy. The disposable test database was stopped. Check `docker compose port app 8000` on resume. [RUNBOOK.md](RUNBOOK.md) covers startup, role examples and test isolation.

The combined `docker compose run --build --rm tests` passed all five cases. A later `docker compose run --rm --pull never tests` matched all ten app, SQL and test inputs and passed five cases with one dependency warning. Chrome passed keyboard and phone-width checks. The placement and staff note survived `docker compose restart app db`. A physical scanner remains untested. Demo identities are simulated. Use only disposable PostgreSQL for destructive checks.

1. Open [inventory](http://127.0.0.1:8001/). Type G-104 and press Enter. Show Acme in Dallas, T-07, slot 3. Type an unknown serial. The old result disappears and Enter shows the error. Scan G-106 to try again.
2. Select Clear and then [Open slots](http://127.0.0.1:8001/?available=true). Show the vacant Acme position in Austin, T-12, slot 5. Use [the customer example](RUNBOOK.md#demo-serial-lookup-and-vacancies) to compare Acme with staff.
3. Explain the database rule aloud. "We keep an inventory of real slots. Each GPU references a slot for its original customer, and PostgreSQL allows one occupant. A vacancy is a catalog position with no occupant."

## First action

Ask the new lead to show the FT-04 acceptance example before editing. After a flag, G-104 still occupies slot 3 and the first milestone is "Issue reported". An independent reviewer should check one question. If saving the event fails, does the flag roll back while placement, ownership and the staff note stay intact?
