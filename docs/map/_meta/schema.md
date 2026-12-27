# Map records

Use an [object](../_templates/object.md) for a stored entity or API projection and a [process](../_templates/process.md) for a workflow. Give each one a short heading and description. Paths in entity are repository-relative. Process inputs and outputs link to object files relative to the process.

- `live` means wired into the app. `leftover` marks an older path still present. `ghost` marks a name without a running implementation.
- Start with `status: stub`. Use `verified` after checking source links with line numbers and recording the date and Git revision. Use `stale` when the evidence changes.
- Link the first affected behavior and an adjacent behavior outside the change. Point to the test that distinguishes them.
- Generate each folder's index with [index.py](../_tools/index.py). Follow the [checks](../CONTEXT.md#check) before handing off.

Use an empty produces list for a read that returns an existing record. A named projection such as customer history can be a separate output.
