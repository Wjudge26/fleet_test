---
name: write-spec
description: "Write technical behavior and acceptance examples from the PRD."
---

# write spec

Read docs/PRD.md. Give requirements stable IDs in docs/SPEC.md. For each critical workflow include initial state, allowed role, action, result and failure with no partial mutation. Cover PostgreSQL data ownership, API contracts, retries, customer isolation, history and visible states. Include a physical trace with synthetic serials. Identify ambiguous decisions before encoding them. Keep this local.
