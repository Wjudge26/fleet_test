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

## 004. Pass the simulated cooling test at 80°C or below

**Accepted on 2026-12-27 by Billy.** For [FT-08](TICKETS.md#ft-08-record-a-repair-and-test-attempt), staff enter a synthetic temperature in Celsius. PostgreSQL calculates the result. Exactly 80°C passes. A higher value fails. A technician cannot choose the result independently of the reading.

Each repair starts a new revision. Only the latest cooling test on the current revision can count toward release. Keep earlier attempts private and leave the order open. A single temperature makes the exercise repeatable. Revisit the rule before evaluating physical hardware. FT-09 owns approval.

## 005. Warehouse QA lead approves return dispatch

**Approved by Billy on 2026-12-27.** For [FT-09](TICKETS.md#ft-09-release-a-tested-card-to-acme), the simulated Warehouse QA lead (`qa_lead`) reviews the latest cooling test for the current revision. Approval records the order, test attempt, work history version, approver, UTC time and customer text. A new repair or test requires another review. The technician can record work. The QA lead alone can approve and dispatch.

The lead approves "Cooling test passed." and confirms dispatch to the original customer separately. This fixed sentence keeps staff notes off the public timeline. Acme sees the message once on shipment. The transport team holds the GPU until installation and the order stays open. Revisit the fixed wording when the warehouse supports another test type. The demo header simulates roles. Production would require authenticated identities.
