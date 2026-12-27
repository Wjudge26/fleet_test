# Milestone 2 demo

Open [the saved receipt](http://127.0.0.1:8016/receiving?serial=G-104) and [Acme's history](http://127.0.0.1:8016/gpus/G-104/history) to compare the finished views. The demo runs on a disposable PostgreSQL service. Stopping its database clears the demo. The regular inventory uses its own volume.

## Start a fresh rehearsal

Use PowerShell in the repo root after [local setup](RUNBOOK.md). If a completed demo occupies port 8016, use the reset below first.

```powershell
docker compose -p fleet_m2_demo run --build --rm --pull never -d --name fleet-m2-site -p 127.0.0.1:8016:8000 tests python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Three minutes with G-104

1. **First minute.** Open [G-104](http://127.0.0.1:8016/?serial=G-104). Point out Acme, Dallas T-07 and slot 3. Enter "Cooling issue" and flag the GPU. Refresh to show that G-104 still occupies slot 3. Confirm physical removal. Check Open slots for slot 3. Look up G-104 again and confirm dispatch to Dallas warehouse.
2. **Second minute.** Open [Receiving](http://127.0.0.1:8016/receiving). Type G-104 and press Enter. Check Acme, the original slot and destination. Choose B-02 and select Receive GPU. Refresh or scan again. Compare the work order number and original receipt time. The form now shows the saved order.
3. **Third minute.** Open [Acme inventory](http://127.0.0.1:8016/acme) and select G-104. Read the three dated updates in order. "Issue reported", "On the way to the warehouse", "Received at the warehouse". Compare the [staff record](http://127.0.0.1:8016/?serial=G-104). Staff also see removal, the cooling symptom, bench and team. Look up G-106 under Acme to show the customer boundary.

## Reject a second receipt

After receiving G-104, send a new request ID with the original dispatch version. Expect HTTP 409. The query shows four staff actions, three dated customer messages and one work order at B-02.

```powershell
$payload = @{version=3; destination='Dallas warehouse'; bench='B-02'; request_id=[guid]::NewGuid().ToString()} | ConvertTo-Json
try {
    Invoke-RestMethod 'http://127.0.0.1:8016/api/gpus/G-104/receive' -Method Post -Headers @{'X-Demo-Role'='staff'} -ContentType 'application/json' -Body $payload
} catch {
    if ([int]$_.Exception.Response.StatusCode -ne 409) { throw }
    '409 duplicate receipt'
}
docker compose -p fleet_m2_demo exec -T test-db psql -U fleet -d fleet_test -c "SELECT e.version,e.action,e.occurred_at,e.milestone,w.order_id,w.bench FROM gpu_events e LEFT JOIN work_orders w USING (serial,version) WHERE e.serial='G-104' ORDER BY e.version"
```

## Two interview questions

**What if the response gets lost?** The browser keeps the same request ID on retry. The receive route calls `receive_gpu` in [receiving.py](../app/receiving.py). It locks the GPU and looks for a matching actor, request and payload. The original event supplies the time and version. The work order supplies the order number and bench. A fresh scan sees a received GPU and gets 409. The lock serializes scans for that GPU. See `test_receive_retry` and `test_concurrent_scans` in [the receipt tests](../tests/test_receiving.py).

**How does Acme avoid seeing staff details?** The history query in [main.py](../app/main.py) checks the customer ID and selects only the public message and date for each approved action. Both views use that query. [History tests](../tests/test_history.py) compare the staff and customer responses. Demo headers simulate identity. Real accounts would need authenticated customer membership.

## Repeat the checks and reset

```powershell
docker compose -p fleet_m2_verify run --build --pull never --rm tests python -m pytest -q --tb=short -p no:cacheprovider
docker compose -p fleet_m2_verify --profile test down
```

To discard only the temporary demo, run these commands. Start a fresh rehearsal to restore the original seed.

```powershell
docker stop fleet-m2-site
docker compose -p fleet_m2_demo --profile test down
```

The demo used synthetic records, keyboard input, live HTTP and PostgreSQL. The PowerShell duplicate returned 409. The integrated checks used the same test service on a separate Compose project. Physical scanner input remains unverified.
