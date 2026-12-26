# Interview project checkpoint

Billy requires a local PostgreSQL demo for an interview. The workflow in [PROJECT.md](../PROJECT.md) is a proposal. Scope and business rules are open.

Billy wants staff to see each GPU's customer, location and status. He wants warehouse workers and customers to use the same inventory system. The proposed demo follows one serial through refurbishment and reinstallation.

The proposed customer view shows dated milestones and a repair summary. Staff keep internal notes and raw test results private.

The architect created the setup in [SPEC.md](SPEC.md) for S1 and S2. Local untracked files include app/, db/, tests/, Dockerfile, compose.yaml, requirements.txt, .env.example, ignore files and docs/. Git ignores .env. Billy approved setup downloads. Both services are running. Use `docker compose up -d --wait` after stopping them. Syda uses port 8000, so this checkout uses 8001.

Open [inventory](http://127.0.0.1:8001/) and follow [the staff note example](RUNBOOK.md#check-a-staff-note). The main chat ran `docker compose run --build --rm tests` successfully and stopped test-db. A live staff note survived `docker compose restart app db`. Acme could neither edit the note nor read Birch's card. [RUN.md](RUN.md) records the results.

Billy can explain the demo in one sentence. "The API checks the simulated role, scopes the database query to the customer and leaves internal notes out of the customer response." Anyone can simulate staff locally. Review question for later work: Does every new endpoint enforce the same customer boundary?

## Workflow review

Billy confirmed that the same GPU can return to any open slot for its original customer. See [decision 001](DECISIONS.md) and R1 in [SPEC.md](SPEC.md). The [workflow map](WORKFLOWS.png), [plan](PLAN.md) and [database proposal](ARCHITECTURE.md) are ready for discussion. This milestone changed docs only. The application still represents installed cards and notes.

## Board preparation

Use the [milestone map](TICKETS.md#milestones-and-parallel-work) and the Trello **Parallel path** filter to find independent work. Start FT-02 and FT-03 together if two people are available. Coordinate the inventory query, template and shared tests before merging. FT-04 requires evidence for FT-01, FT-02 and FT-03. FT-13 can branch off after FT-03. The updated create-tickets skill adds milestone, work order and reverse links to future cards.

The [system view](SYSTEM.md) includes Mermaid and an image. The [receiving mockup](UI.md) shows the proposed scan of G-104 at B-02. [The backlog](TICKETS.md) contains 17 cards. FT-02 and FT-03 are ready. FT-01 asks Billy to settle vacancy timing. We recommend physical removal. Sprint 1 assumes ten hours including review. Review that budget before committing dates.

Billy supplied the private [Fleet Test board](https://trello.com/b/OeLd7RBF/fleet-test). Use Trello for live status. The board description covers local setup and the demo. Use [FT-02](https://trello.com/c/7ZoAWN8B) to begin serial lookup. Billy can also review FT-01 before the first move. The architect ran once during setup. Builder, test_engineer and code_reviewer remain available. See [skill evidence](SKILLS.md).
