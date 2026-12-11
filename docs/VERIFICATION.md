# Verification in this workspace

Reviewed using the exact Task 2 PDF supplied beside the project. Final checks were refreshed on 11 December 2026.

## Completed checks

- React production build: successful with Vite 7.3.8 and React 19.3.1, using the committed pnpm lockfile.
- Backend: 56 passing tests, including actual MySQL integration tests. One upstream Starlette/httpx deprecation warning is emitted by the current test client; it does not affect the results.
- Persistence: create/update committed to MySQL and read back from a separate SQLAlchemy session.
- Original cases through the running HTTP API: `201, 422, 201, 422, 201, 409, 201, 422, 201, 201`.
- Read: six valid unique records created.
- Edit: Prem Kumar's email changed to `gokul@infocare.com`.
- Delete: Sam Kerr deleted; five records remain.
- Evidence saved locally as `output/task2-evidence.json`. It records the original inputs, responses and before/after lists.
- Browser checks: React renders against FastAPI; original test 8 shows both field errors; Prem Kumar's edit form saves and details show the required email; remark regeneration updates the saved analysis metadata.
- Additional browser checks: valid Sam Kerr form creation, search by the updated email, review filtering, deletion dialog/cancellation, desktop and 390-pixel phone layouts without page overflow. No browser warnings or errors were captured. The extra Sam Kerr test record was removed through the API afterward, restoring the five-record result.
- API adapter tests cover a simulated successful external response, blocked/malformed responses, HTTP errors, missing credentials, network errors and timeouts. These are mocked tests, not proof of an actual live provider request.
- Live-provider configuration uses `gemini-3.5-flash-lite`. A synthetic request containing only non-identifying example lab values returned the required structured response. No API key is stored in source or written to verification output.

## Local MySQL runtime

Docker Desktop on this computer failed during startup because of its inference-manager socket. Its existing data was left intact. For actual database verification, the official MySQL 8.4.13 Windows ZIP was downloaded from Oracle's MySQL CDN and checked against the checksum on the [vendor download page](https://dev.mysql.com/downloads/mysql/8.4.html?os=3).

The isolated server and its data live under ignored `.runtime/`, bind only to `127.0.0.1:3307`, and use credentials generated in the ignored `.env`. No Windows service or existing MySQL installation was replaced.

To restart the optional workspace-local database:

```powershell
.venv\Scripts\python scripts/portable_mysql.py
```

To start the prepared workspace (portable MySQL, built React app and FastAPI) together, run from the project root:

```powershell
.venv\Scripts\python scripts/start_local.py
```

Open `http://127.0.0.1:8000`. If you change frontend source, run `pnpm build` in `frontend`, then restart FastAPI. For fresh installations use Docker or a properly configured MySQL service, as described in README. `.runtime/` is intentionally excluded from source delivery.

## Still needs the candidate

- Restart the backend, regenerate one saved record and confirm the UI displays **AI-generated remarks** with `Gemini · gemini-3.5-flash-lite`. This final UI action is needed because the running process caches configuration and the candidate asked that the application not be launched automatically.
- Record a narrated app demonstration and code explanation using `VIDEO_WALKTHROUGH.md`.
- Complete your own candidate information and review the job conditions.
- Create/publish the GitHub repository, check the source contents for secrets, and provide its link with the video. No GitHub repository was published or email sent from this workspace.

The Docker configuration is provided, but the full Docker image was not built here because the Docker engine could not start. Runtime functionality was verified using the same React/FastAPI source against native MySQL.
