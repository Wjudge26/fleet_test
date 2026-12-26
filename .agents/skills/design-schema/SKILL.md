---
name: design-schema
description: "Model physical GPU custody, installation and lifecycle in PostgreSQL before writing migrations."
---

# design schema

Start with approved examples and list the queries they require. Draw the relationships and name the authoritative source of current placement. Specify keys, constraints, history, scoped customer access and indexes tied to reads. Walk through simultaneous claims on one slot, a retry and a rejected move. Decide where each invariant is enforced. Save the outline in docs/ARCHITECTURE.md. Leave migrations to scaffold.
