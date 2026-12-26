# Project decisions

## 001. Return the GPU to its original customer

**Accepted on 2026-12-26 by Billy.** A technician can install a refurbished GPU in any open slot assigned to its original customer. See [R1](SPEC.md) and [the placement design](ARCHITECTURE.md).

The original slot may already contain another GPU. Requiring the same tower or site would prevent the technician from using available capacity elsewhere. Assigning the GPU to another customer would violate the return agreement. Keep the original customer fixed and record each past installation in history.

The tradeoff is that the technician needs a reliable list of open slots across the customer's sites. Recheck availability at installation. Revisit eligibility if a customer introduces restrictions on particular sites, models or towers. Physical removal as the moment of vacancy is still a proposal.
