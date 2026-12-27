# Find a record

## Inputs

- [Migrations](../../../db/migrations/) and [API](../../../app/main.py)
- [Receiving transaction](../../../app/receiving.py)

## Process

Choose the record that owns the value. Check later migrations for altered constraints and views. Follow the reader and writer before editing.

## Outputs

Use the [object template](../_templates/object.md) in [placement](placement/_index.md), [service](service/_index.md) or [access](access/_index.md).

## Check

Confirm keys, constraints and public fields against source. Run the [map checks](../CONTEXT.md#check).
