# HealthNote

A patient blood-test workspace built for Gokul Infocare Task 2, using **React + FastAPI + MySQL**. Create, read, edit and delete patient records, validate the original assignment cases, and generate educational health-risk remarks through Google's Gemini API.

The app runs locally. It starts in explicitly labelled offline demo mode so the interface and validation work without an API key. **Demo mode does not fulfil the external-AI requirement.** Enable live Gemini and verify a successful result before recording the final submission.

## Start with Docker

Requirements: Python 3.11+ for the configuration helper, and a working Docker Desktop with Linux containers.

Run these commands from this directory:

```powershell
python scripts/setup_env.py
docker compose up --build -d
```

Open **http://127.0.0.1:8000**. API documentation is at **http://127.0.0.1:8000/docs**. MySQL is bound to `127.0.0.1:3307`; its named volume retains records when containers stop. Use `docker compose stop` to stop services without deleting data.

The setup helper generates random database passwords in the ignored `.env`. It never overwrites an existing configuration. Do not remove the MySQL volume to fix an application error; that deletes stored records.

## Local development

Requirements: Python 3.11+, Node.js 22.12+ (or a supported newer Node version), pnpm 11, and MySQL 8.4. Docker can run only the database:

```powershell
python scripts/setup_env.py
docker compose up -d db
python -m venv .venv
.venv\Scripts\python -m pip install -r backend/requirements-dev.txt
cd backend
..\.venv\Scripts\python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
cd frontend
corepack enable
pnpm install --frozen-lockfile
pnpm dev
```

Open **http://127.0.0.1:5173**. Vite proxies `/api` to FastAPI, so no permissive CORS configuration or browser-side API key is needed. If using an existing MySQL installation, create a database and restricted application user, then set the `DB_*` fields in `.env` to match. SQLAlchemy creates the patient table on API startup; it does not create the database or migrate an existing table.

For this workspace, an optional portable MySQL instance may exist under ignored `.runtime/`. Its startup instructions are in [local verification](docs/VERIFICATION.md); it is not part of the distributable source.

The prepared copy in this folder can be started with `.venv\Scripts\python scripts/start_local.py`, then opened at `http://127.0.0.1:8000`.

## Enable the external AI

1. Obtain your own [Gemini API key](https://aistudio.google.com/apikey).
2. Edit the local `.env`: set `AI_PROVIDER=gemini`, `GEMINI_API_KEY` to your key, and `GEMINI_MODEL` to a model available to your project. The default is `gemini-3.5-flash-lite`.
3. Restart the backend. With Docker, use `docker compose up -d --force-recreate app` so updated environment values are loaded.
4. Add a record or open a saved record and choose **Regenerate remarks**. Confirm its status is **AI generated**, not **Offline demo** or **Analysis unavailable**.

FastAPI sends only age and the three lab values, with units. Names, email addresses and exact birth dates are omitted. A connection error, timeout, quota error, blocked response or invalid JSON leaves the validated patient saved with a visible `unavailable` status and a retry action. Live failures never silently become offline predictions. Contact-only edits reuse the existing remarks; lab-value or birth-date edits regenerate them.

The integration follows the [Gemini generateContent API](https://ai.google.dev/api/generate-content). `backend/app/ai.py` contains the prompt, request, schema, output checks and error handling. API calls can consume your provider quota.

If a generation request returns 404, the model may be unavailable to your API project even when model discovery lists it. This workspace uses `gemini-3.5-flash-lite`, which successfully returned the application's required structured response during a synthetic live-provider check. Restart FastAPI after changing `.env`; settings are cached for the process lifetime. A 503/high-demand response is a provider availability issue: wait before retrying rather than repeatedly changing model names.

Dashboard review counts reflect each record's saved review label, including clearly labelled demo results. A failed analysis changes that record to `unknown`, so it stops contributing to the review counters. This status change does not indicate a change in the patient's laboratory measurements.

## Task 2 demonstration

The **Task 2 verification** screen preserves all ten supplied rows, including their errors. Run cases once against an empty database. Expected responses:

| Test | Outcome | Explanation |
| --- | --- | --- |
| 1 | Created | Robyn Pears is valid. |
| 2 | Rejected · 422 | `hunter@gmail` has no domain suffix. |
| 3 | Created | Darryl Tim is valid. |
| 4 | Rejected · 422 | `31.11.2001` is impossible: November has 30 days. |
| 5 | Created | Sam Kerr is valid. |
| 6 | Rejected · 409 | Same normalized name and birth date as test 1. |
| 7 | Created | Madison XI is valid. |
| 8 | Rejected · 422 | Birth date is in the future as of the assignment review; the email lacks `@`. Both errors are returned. |
| 9 | Created | Tenille Singh is valid. |
| 10 | Created | Prem Kumar is valid. |

Then show the six saved records, edit any one email to `gokul@infocare.com`, delete one record with the confirmation dialog, and show the remaining five. The UI can export the case results as JSON.

The duplicate policy is an explicit design choice, not a requirement specified in the brief. It prevents repeated records for the same normalized full name and birth date. In a real patient system an assigned patient identifier would handle people sharing those details.

The form displays `dd/mm/yyyy`. Import validation also accepts the PDF's `dd.mm.yyyy` format; only the date representation is normalized. The original JSON fixtures are never modified. Invalid dates and emails are never repaired automatically.

For repeatable API evidence, run `python scripts/demo_workflow.py` with the API running and an empty database. This executes the create/list/edit/delete sequence through HTTP, edits Prem Kumar and deletes Sam Kerr, then saves `output/task2-evidence.json`. It refuses to touch a nonempty workspace.

## Project layout

```text
backend/
  app/
    main.py          FastAPI routes, errors, lifespan and static React serving
    config.py        Environment-based settings and escaped MySQL connection URL
    database.py      SQLAlchemy engine and request-scoped sessions
    models.py        MySQL patient table and duplicate constraint
    schemas.py       Typed API input and configuration schemas
    validation.py    Calendar, email and numeric business validation
    services.py      CRUD, duplicate detection and AI refresh decisions
    ai.py            Gemini adapter and separately labelled demo rules
  tests/             Unit tests and isolated real-MySQL integration tests
frontend/
  src/components/    Form, record detail, dialog and assignment case runner
  src/App.jsx        Workspace, directory, filters and integration screen
  src/api.js         HTTP transport and safe error handling
data/task2_cases.json Exact ten assignment rows
scripts/             Environment setup and reproducible HTTP demonstration
docs/                Requirements, code explanation and submission guidance
compose.yaml         MySQL + application, with persistent storage
Dockerfile           React build followed by the Python runtime
```

## Verification

```powershell
cd backend
..\.venv\Scripts\python -m pytest -q
cd ../frontend
pnpm build
```

MySQL integration tests create a uniquely named `healthnote_test_*` database using `MYSQL_ROOT_PASSWORD` from the local `.env`, test against real MySQL, and remove only that temporary database. They never clear application records. They are explicitly skipped if MySQL or root test access is unavailable. Run `pytest -m "not mysql"` for unit tests alone. See [verification notes](docs/VERIFICATION.md) for checks performed in this workspace.

## API

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Confirm API and MySQL connectivity |
| GET | `/api/config` | Provider/model status without secrets |
| GET | `/api/patients?q=...` | List/search records |
| GET | `/api/patients/{id}` | Read one record |
| POST | `/api/patients` | Validate, analyse and create |
| PUT | `/api/patients/{id}` | Validate and replace patient fields |
| DELETE | `/api/patients/{id}` | Delete a record |
| POST | `/api/patients/{id}/predict` | Regenerate remarks |
| GET | `/api/task-cases` | Read unchanged assignment fixtures |

Write requests require `X-Requested-With: HealthNote` and a JSON body for create/update. Swagger UI shows this required header with its default value already filled. Invalid fields return 422, duplicate patients 409, missing records 404 and database outages 503. A valid record with a provider failure still returns 201/200, with `ai_status=unavailable`; consumers must inspect that status.

## Limits and submission

This is a localhost evaluation app, without authentication or a clinical validation study. Do not expose it publicly or enter real patient data without adding access controls and a suitable data-handling process. The remarks are educational screening suggestions, not a diagnosis or a validated probability of disease. Glucose fasting status, sex, symptoms, pregnancy and lab reference ranges are unknown. Haemoglobin in g/dL is not HbA1c.

Demo thresholds illustrate the workflow; they are not a clinical triage system. Context for interpreting glucose and cholesterol is available from [NIDDK](https://www.niddk.nih.gov/health-information/diabetes/overview/tests-diagnosis) and [NHLBI](https://www.nhlbi.nih.gov/files/docs/guidelines/atglance.pdf).

Before submission, use [the requirements checklist](docs/REQUIREMENTS.md), [recording guide](docs/VIDEO_WALKTHROUGH.md), [code walkthrough](docs/CODE_WALKTHROUGH.md), and [candidate information form](docs/CANDIDATE_INFORMATION.md). Configure live AI, record the demonstration, fill your own candidate information, and publish the sanitized source to your GitHub account. The project does not invent those personal details or claim an external upload has occurred.

See [GitHub submission instructions](docs/GITHUB_SUBMISSION.md). Generate a source-only ZIP with `python scripts/package_source.py`.
