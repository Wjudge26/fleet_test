# Local setup and proposed demo

## Repository setup

S1. Start FastAPI and PostgreSQL with Docker Compose. Persist demo data in a named volume. Serve a local HTML inventory page and JSON API. Run checks on a separate disposable PostgreSQL database.

S2. Apply versioned migrations and load synthetic data twice. Show G-104 once in Acme's Dallas T-07 slot 3. Include a second customer. Prove a staff write through the API, read it back and check persistence after restart. A staff-only internal note is enough for this setup check. Use simulated identities. Keep database credentials out of Git.

## Proposed workflow after setup

W1. Staff flag an installed card, then record removal. Only removal frees the slot. A warehouse worker receives an in-transit card once and opens a work order. A duplicate receipt returns 409 and preserves the original work order and history.

W2. A warehouse worker records repair and test results. Failure sends the card back for repair. Only a passing result allows release. A technician reinstalls the released card for its original customer. Reject another customer's slot or an occupied slot with 409. Keep the original customer on every move.

W3. Store each accepted change and its dated history in one PostgreSQL transaction. A rejected action leaves both intact. Show current location, custody and status to staff. Scope customer reads by simulated identity on the server. Return 404 for another customer's serial. Show only public milestones and repair summaries. Keep internal notes and raw results private. Customer writes return 403.

R1. Billy confirmed that any open slot assigned to the original customer qualifies. Given a released Acme G-104 and a free Acme slot in another tower at another site, accept installation and retain customer acme. Reject a Birch slot even if vacant. If two technicians claim the same open slot with different GPUs, exactly one succeeds. The losing GPU keeps its previous placement and history. These are future checks.

U1. In the proposed staff view, type or scan G-104 and press Enter. Display its customer, placement and status. Changing the serial clears the old result. An unknown serial gives a visible error with no mutation. Only a confirmed receipt with a valid bench can open a work order. Check keyboard operation and narrow screens against [the UI plan](UI.md).

Proposed API examples include GET /api/gpus/G-104 and POST /api/gpus/G-104/receive. Confirm open workflow choices in PRD.md before implementing W1 through W3.
