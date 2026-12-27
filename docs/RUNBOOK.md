# Start the local inventory

Use Docker Desktop with Linux containers and Compose. Run these PowerShell commands in the repo root. On a fresh checkout, create the local settings once.

```powershell
if (!(Test-Path .env)) {
    $password = [guid]::NewGuid().ToString('N')
    (Get-Content .env.example) -replace '^POSTGRES_PASSWORD=$', "POSTGRES_PASSWORD=$password" | Set-Content .env -Encoding ascii
}
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
docker compose port app 8000
```

The first build downloads missing base images and packages from Docker Hub and PyPI. For offline use, load prebuilt app, test and PostgreSQL images before starting Compose with `docker compose up -d --no-build --pull never`.

Open the address printed by `docker compose port app 8000`. Billy's checkout uses [port 8001](http://127.0.0.1:8001/) because Syda uses 8000. Fresh checkouts default to 8000. The app applies numbered SQL files in filename order and loads synthetic rows on startup. Repeat the setup with `docker compose exec app python -m app.database`. Add new migrations as new files and rebuild the image after edits.

## Demo serial lookup and vacancies

Open the inventory and type `G-104`, then press Enter. Acme's GPU is in Dallas, T-07, slot 3. Type an unknown serial and confirm the previous result disappears. Press Enter to see the error. Scan G-104 again or select Clear to restore the list. Choose Open slots to see the empty positions. The Acme demo has Dallas T-07 slot 4 and Austin T-12 slot 5.

```powershell
$address = docker compose port app 8000
Invoke-RestMethod "http://$address/api/slots?available=true" -Headers @{'X-Demo-Role'='acme'}
```

The page defaults to simulated staff. The API requires the demo header. A scan only reads inventory. Staff can still edit a note as shown below.

## Check a staff note

Use the synthetic demo only. Anyone on this computer can simulate staff. The command replaces G-104's internal note.

```powershell
$address = docker compose port app 8000
$card = "http://$address/api/gpus/G-104"
$staff = @{'X-Demo-Role' = 'staff'}
Invoke-RestMethod "$card/note" -Method Put -Headers $staff -ContentType application/json -Body '{"internal_note":"Checked fan"}'
docker compose restart app
Invoke-RestMethod $card -Headers $staff
Invoke-RestMethod $card -Headers @{'X-Demo-Role' = 'acme'}
```

After the app starts, staff should see "Checked fan". Acme should see the installation details alone. If a request fails during restart, wait for the server to finish startup and retry the read.

## Run the checks

```powershell
docker compose run --build --rm tests
docker compose stop test-db
```

The test service uses a separate PostgreSQL database in memory. Stopping test-db discards its data. The test starts the application twice and checks for one G-104 and the saved note. To verify the demo volume too, run `docker compose down`, then `docker compose up -d --wait` and repeat the staff read.

## Pull request checks

[Fleet Test CI](../.github/workflows/ci.yml) checks pull requests targeting `main` or `M2` and pushes to either branch. It includes documentation changes. Each job runs on its own GitHub-hosted Linux runner with a fresh Compose project and an ephemeral database password.

| Required check name | What must pass |
|---|---|
| `Fleet Test PostgreSQL tests` | The Compose tests service builds the Python 3.13 image and runs pytest once on PostgreSQL 16. The existing health check gates startup. FastAPI applies the SQL migrations and seed data. Tests require host `test-db` and database `fleet_test`. |
| `Fleet Test container smoke test` | The Dockerfile's default Uvicorn command serves the inventory containing G-104 and a nonempty stylesheet over HTTP. The app uses its own fresh database on this runner. |

The Dockerfile installs the pinned packages in `requirements.txt` with pip. The HTML templates and static assets ship in that image. This repository has no separate frontend build, type checker, linter or publishing workflow.

### Run both checks locally

Use Docker Desktop and PowerShell 7 with the local settings above. These commands create a unique Compose project and let Docker choose a free loopback port. They leave the regular demo volume alone.

```powershell
$project = "fleet-ci-" + [guid]::NewGuid().ToString('N')
$originalPort = $env:APP_PORT
try {
    $env:APP_PORT = '0'
    docker compose -p $project run --build --rm tests
    if ($LASTEXITCODE) { throw 'PostgreSQL tests failed' }
    docker compose -p $project up -d --build --wait app
    if ($LASTEXITCODE) { throw 'App startup failed' }
    $address = docker compose -p $project port app 8000
    if ($LASTEXITCODE -or !$address) { throw 'App port unavailable' }
    $page = Invoke-WebRequest "http://$address/" -RetryIntervalSec 1 -MaximumRetryCount 10
    if (!$page.Content.Contains('G-104')) { throw 'Missing G-104' }
    $css = Invoke-WebRequest "http://$address/static/inventory.css"
    if (!$css.RawContentLength) { throw 'Empty stylesheet' }
} finally {
    $env:APP_PORT = $originalPort
    docker compose -p $project --profile test down --volumes
}
```

Keep the generated project name on the cleanup command. It deletes only the temporary project's volumes. The Actions jobs run in parallel on separate disposable runners.

### Verify on GitHub

1. Merge the workflow through a PR into the target branch. Open a small follow-up PR into that branch. A docs-only change is sufficient.
2. In **Checks**, find both names above. Inspect the PostgreSQL test result and the container startup and HTTP checks. Push one more commit to the open PR and verify both checks run again for the new revision.
3. After merge, check **Actions** for the push run on the target branch. Repeat for the other branch when it receives the workflow.
4. An administrator can select both exact names under **Settings**, **Rules**, **Rulesets**, **Require status checks to pass**. Check that the ruleset targets the intended branches and is active. Publishing and deployment need separate authorization.

## Recover startup

Run `docker desktop start` if Docker cannot reach its engine. Use `docker compose logs app db` for startup failures. If port 8000 is busy, change APP_PORT in .env and use that port in the commands. Keep the password that initialized the volume. Restore the original .env if credentials differ. Use `docker compose down` to stop the app and keep the named volume. Avoid the volume deletion flag.
