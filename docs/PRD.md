# GPU inventory and refurbishment

The startup needs to locate a physical GPU across customer sites and warehouse work. Staff need its customer, location, status and custody. Warehouse workers need to identify a card by serial and update a work order. Customers need dated progress and a repair summary for their own cards.

Billy requires local PostgreSQL. A refurbished GPU must go back to its original customer. Any open slot belonging to that customer qualifies, including one in a different tower or site. Use synthetic inventory and simulated roles. The running app reads seeded inventory and persists a staff note.

For the proposed interview demo, follow G-104 in Acme's Dallas tower T-07, slot 3. A technician flags and removes it. The warehouse receives, repairs, tests and releases it. A technician reinstalls it for Acme. Refresh to see the history. Show a duplicate receipt and a different customer's request, then check that the record is intact.

Billy confirmed that flagging a GPU keeps its slot occupied. The technician frees it by confirming physical removal. See [decision 002](DECISIONS.md). Billy approved three dated entries in [decision 003](DECISIONS.md) for the first handoff. Show "Issue reported" at flagging, "On the way to the warehouse" at dispatch and "Received at the warehouse" on first receipt. Repeated scans add no milestones. Release criteria, the repair summary and irreparable GPU handling remain open. Defer live hardware, real accounts and shipping integrations.
