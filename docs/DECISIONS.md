# Project decisions

## 001. Return the GPU to its original customer

**Accepted on 2026-12-26 by Billy.** A technician can install a refurbished GPU in any open slot assigned to its original customer. See [R1](SPEC.md) and [the placement design](ARCHITECTURE.md).

The original slot may already contain another GPU. Requiring the same tower or site would prevent the technician from using available capacity elsewhere. Assigning the GPU to another customer would violate the return agreement. Keep the original customer fixed and record each past installation in history.

The tradeoff is that the technician needs a reliable list of open slots across the customer's sites. Recheck availability at installation. Revisit eligibility if a customer introduces restrictions on particular sites, models or towers.

## 002. Free the slot when a technician confirms physical removal

**Accepted on 2026-12-26 by Billy.** A fault flag leaves the GPU in place. The slot becomes available when the technician confirms physical removal. See [FT-01](TICKETS.md#ft-01-prove-the-first-handoff-on-paper) and [W1](SPEC.md).

Staff need to know which positions they can fill. Flagging would advertise an occupied slot. Waiting for warehouse receipt would hide usable capacity during transit. A delayed confirmation can leave an empty slot marked occupied. Revisit the rule if sites need an offline removal process. See decision 003 for the customer timeline.

## 003. Publish three customer updates for the warehouse handoff

**Approved by Billy on 2026-12-26.** Acme needs a dated account of G-104's handoff. The three entries below are the approved customer wording for [FT-01](TICKETS.md#ft-01-prove-the-first-handoff-on-paper). The [spec](SPEC.md) maps them to W1 and W3.

| Staff action | Customer update |
|---|---|
| Flag the issue | Issue reported |
| Confirm dispatch | On the way to the warehouse |
| Confirm warehouse receipt | Received at the warehouse |

Physical removal releases the slot under decision 002. If the card waits for pickup, keep "Issue reported" until dispatch. A repeat receipt adds no entry. Acme sees one dated receipt even when the first response is lost. Staff retain the detailed custody trail.

This replaces the short labels on the original map. The customer can distinguish a reported fault from a shipment. The customer sees less detail during staging. Revisit the wording if customers need an explicit pickup delay or another language. Later repair summaries and release criteria remain separate decisions.
