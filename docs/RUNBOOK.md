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

## Recover startup

Run `docker desktop start` if Docker cannot reach its engine. Use `docker compose logs app db` for startup failures. If port 8000 is busy, change APP_PORT in .env and use that port in the commands. Keep the password that initialized the volume. Restore the original .env if credentials differ. Use `docker compose down` to stop the app and keep the named volume. Avoid the volume deletion flag.
