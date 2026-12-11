# Publish the sanitized source

The working folder contains a local `.env`, dependencies and an optional MySQL runtime. Those are deliberately ignored and must not be uploaded. `output/HealthNote_Task2_Source.zip` contains only the selected source/configuration/documentation files, without credentials, dependencies, database data or local evidence.

## Git workflow

Create an empty repository in your GitHub account. From the `Health_prediction_application` folder:

```powershell
git init
git branch -M main
git add .
git status --short
git diff --cached --stat
```

Check the staged file list. It should contain the React source, backend, test fixtures, tests, documentation, Docker files, GitHub workflow, `.gitignore` and `.env.example`. It must not contain `.env`, `.runtime`, `.venv`, `node_modules`, database files or your completed personal-information form.

After reviewing, commit:

```powershell
git commit -m "Build React FastAPI MySQL health prediction application"
```

Add the empty repository's URL as the `origin` remote using the command GitHub provides, then run `git push -u origin main`. Sign in with your own GitHub account if prompted. This project does not embed a GitHub token or perform an upload automatically.

## Before sending the application

1. Verify a real external Gemini analysis and show its source in the app.
2. Record your narrated demonstration following `VIDEO_WALKTHROUGH.md`.
3. Fill the candidate-information form in a private copy.
4. Verify the repository and video link open for the intended reviewer.
5. Send those items to the recipient specified in the original brief using your own email account.

The source ZIP can be regenerated with `python scripts/package_source.py`. Do not upload the complete working folder as an unfiltered ZIP.
