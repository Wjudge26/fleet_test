# Fleet Test system map

Find a behavior, then follow its source link before editing. Start with [change impacts](effects/CONTEXT.md) for a ticket or [map maintenance](CONTEXT.md) to update a record.

[Look up G-104](processes/Lookup.md) → [Flag](processes/Flag.md) → [Remove](processes/Removal.md) → [Dispatch](processes/Dispatch.md) → [Receive](processes/Receipt.md) → [Open work order](objects/service/WorkOrder.md)

[Acme timeline](processes/History.md) shows the issue, shipment and arrival. Staff also see the removal.

| Question | Open |
|---|---|
| Who owns a GPU and where can it fit? | [Customer](objects/placement/Customer.md) · [GPU](objects/placement/GPU.md) · [Tower](objects/placement/Tower.md) · [Slot](objects/placement/Slot.md) |
| What proves custody or opens a repair job? | [Event](objects/service/Event.md) · [Work order](objects/service/WorkOrder.md) |
| Which updates can a customer see? | [Customer history](objects/access/History.md) |
| How does a GPU get to the bench? | [Running workflows](processes/_index.md) |
| Where should repair and test work start? | [FT-08 dependencies and tests](effects/CONTEXT.md#ft-08) |

A card in the warehouse is a GPU identified by serial. A slot is a physical position. A staff event records a change and a public milestone is the part a customer can see. A work order tracks a GPU at the bench. FT numbers identify development tickets in [the backlog](../TICKETS.md).
