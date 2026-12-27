# Maintaining the system map

## Inputs

- [Project instructions](../../AGENTS.md) and [decisions](../DECISIONS.md)
- [Schema](../../db/migrations/), [running code](../../app/) and [tests](../../tests/)

## Process

Use the [catalog](AGENTS.md) to choose one record. Check the latest migration that affects the field, then the handler and its test. If they disagree with the plan, report the gap. The implementation describes current behavior. [Tickets](../TICKETS.md) describe intended changes. Use [the handoff](../HANDOFF.md) for progress.

## Outputs

Update the affected [object](objects/CONTEXT.md) or [process](processes/_index.md) and its [change links](effects/CONTEXT.md) using the [schema](_meta/schema.md). Preserve the source paths.

## Check

Run from the repository root with Python 3.

```sh
python3.14 -I docs/map/_tools/index.py docs/map/objects/placement docs/map/objects/service docs/map/objects/access docs/map/processes
python3.14 -I docs/map/_tools/links.py .
```

Open each changed citation and confirm its line and meaning. The link checker skips anchors. Follow one ticket from the catalog to source and a regression test. Record the review in [check.md](check.md).
