# Fleet Test | GPU inventory and refurbishment

Billy's interview project is a small B2B inventory management proof of concept. A startup needs one record of each physical GPU across customer data centers, hardware towers, technicians on the floor, warehouse operations and refurbishment. Show how an API connects those views and how a developer can extend it.

## Proposed demonstration for discussion

1. A technician locates synthetic GPU G-104 in tower T-07 at customer A's data center. Its slot and current state are visible.
2. They flag it for refurbishment. A warehouse operator receives that same serial into a work order. Its previous installation stays in the timeline, and the slot becomes free at the agreed transfer step.
3. A technician completes the work and reinstalls it. A customer sees the permitted status and history. Internal notes and another customer's inventory remain private.
4. Refresh the app, then explain one transition using the API request, database constraints, transaction, and a test. Show an invalid transition that leaves the record intact.

## Scope and decisions

These are starting recommendations to discuss. Clarify whether "GPU stack" is a physical grouping, logical pool, or simply a tower's installed cards. Decide when a GPU leaves its slot, whether refurbished cards return to the same customer, and which events a customer may see. Use only questions that change version one. Treat proposed answers as assumptions until settled.

Default to a local app with a small relational schema, migrations, deterministic seeds, a documented API, and one interface with clearly labeled demo roles. PostgreSQL is required. Use an existing local PostgreSQL installation or a local container with a named volume. Check the available tools first. If PostgreSQL is unavailable, prepare the setup, mark database checks blocked, and keep PostgreSQL as the target. Use a separate disposable database for tests. Avoid live hardware, real credentials, external warehouse systems, paid APIs, and AI calls inside the app for this demonstration.

## Ways to show scale without a big build

- Enforce serial uniqueness, one active location per GPU and one occupant per slot. Demonstrate a conflicting assignment and a safe retry. Keep history and current state consistent in a transaction.
- Test two customers with similar records. Scope reads, writes and event details on the server using trusted demo identity context. Explicitly describe the demo's identity limitations.
- Show one measured query with synthetic data, bounded pagination, and an index chosen for that query. Record dataset size, command and observed result. Avoid throughput claims beyond the measurement.
- Explain what you would change first for more sites, concurrent technicians and real customer access. Keep future ideas outside the demo build.

The product owner decides business rules. Keep the first interview short. The project should be small enough for Billy to trace a single GPU live and explain every major design choice.
