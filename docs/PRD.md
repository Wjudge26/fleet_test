# GPU inventory and refurbishment

The startup needs to locate a physical GPU across customer sites and warehouse work. Staff need its customer, location, status and custody. Warehouse workers need to identify a card by serial and update a work order. Customers need dated progress and a repair summary for their own cards.

Billy requires local PostgreSQL. A refurbished GPU must go back to its original customer. Any open slot belonging to that customer qualifies, including one in a different tower or site. Use synthetic inventory and simulated roles. The running app reads seeded inventory and persists a staff note.

For the proposed interview demo, follow G-104 in Acme's Dallas tower T-07, slot 3. A technician flags and removes it. The warehouse receives, repairs, tests and releases it. A technician reinstalls it for Acme. Refresh to see the history. Show a duplicate receipt and a different customer's request, then check that the record is intact.

The [project plan](PLAN.md) proposes freeing the slot on physical removal and showing customers dated milestones with a repair summary. Billy still needs to review those details, the release criteria and the process for a card that cannot be repaired. Defer live hardware, real accounts and shipping integrations.
