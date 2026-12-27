# First screens for Fleet Test

[System diagram](SYSTEM.md) · [Tickets](TICKETS.md) · [Editable receiving screen](RECEIVING.svg)

![Warehouse worker looking up G-104 before receipt](RECEIVING.png)

The mockup shows a match before receipt. Open [Receiving](http://127.0.0.1:8001/receiving) from staff inventory and scan a dispatched serial. Staff can see the source, destination, bench and work order. The [Acme demo](http://127.0.0.1:8001/acme) links to each owned GPU's dated history. See [the three-minute demo](DEMO.md).

| Who | Screen | Main action | What confirms the change |
|---|---|---|---|
| Site technician | Inventory and serial detail | Flag, then confirm removal. On return, choose an eligible open slot. | Show the tower and slot before and after each move. |
| Warehouse worker | Receiving | Scan or type one serial, verify the origin and choose the receiving bench. | Show the saved work order number and a button to scan the next GPU. |
| Repair technician | Work orders | Open the oldest assigned job, record the repair and test the latest revision. | Show every attempt and the reason release is blocked. |
| Customer | My GPUs | Open their read-only history and approved repair summary. | Show dated milestones, next step and current status. |

## How receiving should feel on the floor

1. Put keyboard focus in the serial field. Enter looks up the GPU without moving it. A scanner can act like a keyboard. Clear the prior match if the worker changes the serial.
2. Show the customer, previous slot and destination. For an unknown serial or wrong destination, show the mismatch and leave the shipment alone.
3. Require a valid bench. Show the proposed customer update next to the staff information. Let the worker submit once. Announce success or a conflict in text.
4. For a lost connection, keep the same request ID and retry the original submission. For an already received card, show the existing work order and last receipt time to authorized staff.
5. On a narrow screen put the scan and receipt controls first, then the history. Use visible labels, clear keyboard focus and text for every state. A customer must receive a separate server-filtered response.

## Review walkthrough

In Sprint 1, scan G-104 and verify its current slot. In Sprint 2, show G-104 in transit and select B-02. Submit twice and refresh. The worker should see one work order. Acme should see one dated receipt. The customer view must omit the bench, internal note, raw tests and Birch's inventory.
