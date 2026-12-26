---
name: scaffold
description: "Bootstrap a runnable local PostgreSQL application after agreeing on a spec."
---

# scaffold

Inspect existing files, runtimes, PostgreSQL and local container options. Preserve the repo setup. Use design-system for missing application boundaries. Use design-schema if the project lacks a database outline. Choose a small framework Billy can explain. Keep the database PostgreSQL in development and integration checks. If tooling is missing, document a precise setup and leave the affected checks blocked.

Create real entry points and working commands for starting the app, configuring it via .env.example, applying versioned migrations, loading idempotent synthetic fixtures, and running checks. Ignore secrets and build output. Support native PostgreSQL or a local container with persistent storage. Keep test and demo databases separate. Add CI with a PostgreSQL service if the repo supports it.

Use a clean disposable database. Apply migrations, seed twice without duplicate inventory, start the app, write and read a sample through its actual interface, and verify persistence after restart. Never reset a shared database. Place exact commands and recovery instructions in docs/RUNBOOK.md. Return results, blockers and the working example for the first builder.
