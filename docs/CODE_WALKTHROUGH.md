# Explain the application

## Follow a create request

1. `PatientForm.jsx` owns the six editable values with React state. Submit calls `api.js`, which sends JSON to `/api/patients` with a same-origin custom header. No API key is present in the browser.
2. FastAPI's `PatientInput` rejects missing fields, unexpected fields and wrong types. Strict numeric unions prevent `true` from becoming `1`.
3. `validate_patient` checks all business rules together. It uses a real calendar parser, compares DOB with today, validates email syntax and parses finite positive numbers. It reports a dictionary keyed by field, allowing React to show each error beside its input.
4. `save_patient` searches for a duplicate normalized identity. This is a deliberate local duplicate policy. The database uniqueness constraint also protects concurrent inserts.
5. `predict` selects only the configured provider. In live mode `gemini_prediction` sends age and lab values using `requests.post`, a connect/read timeout and an API-key header. The prompt supplies measurement units and the missing clinical context.
6. A JSON response is checked for a completed generation, nonempty bounded remarks and an allowed priority value. Malformed or blocked output is not trusted. Provider errors become an `unavailable` result, not a demo result.
7. SQLAlchemy adds the ORM object, commits, refreshes the database values and serializes the response. MySQL persists the data between requests and restarts.
8. React reloads the directory and opens the new patient's details. Output is rendered as text by React, rather than inserted as HTML.

## Read, edit and delete

The list endpoint uses SQLAlchemy bound parameters and literal search escaping. The UI also filters the loaded records for responsive search and review-status filtering. A detail endpoint returns one record; the interface already has that record from the list.

PUT accepts all six editable fields. It runs the same validation and excludes the current row from duplicate checks. If only the email or name changed, it reuses the stored analysis. Lab-value or birth-date edits trigger a new prediction. A database session rolls back a failed uniqueness check.

DELETE looks up the ID, deletes that one object and commits. The React confirmation dialog prevents an accidental click from immediately deleting a record. The directory reloads after the operation.

## MySQL structure

`Patient` maps to `patients`. Birth dates use DATE. Measurements use DECIMAL with six fractional digits so the accepted precision is retained. Text remarks, provider, model, status and timestamps are saved alongside the patient values. `identity_name` stores case-folded, whitespace-normalized names for duplicate checks; display names and email casing are retained.

Every FastAPI request gets its own SQLAlchemy Session. Connections are pooled, checked before reuse and recycled to reduce stale MySQL connections. Credentials come from `.env` through Pydantic settings. `URL.create` correctly handles reserved characters in passwords without manually joining a connection string.

## Why two validation layers?

Pydantic defines the API contract and rejects incorrect JSON shapes/types. Business validation handles calendar/email/numeric rules and collects multiple field errors. The database supplies final structural checks. UI hints make input easier, but the server remains authoritative.

## AI limitations to explain

Three blood results do not establish a diagnosis or a reliable disease-risk probability. Fasting status, sex, symptoms and reference ranges affect interpretation. The prompt prevents confusing haemoglobin with HbA1c, asks for possible concerns with uncertainty and avoids treatment instructions. This app has not been validated for clinical decision-making.

The review labels are generated suggestions rather than validated medical scores. Offline demo thresholds are illustrative local rules. A real API key must be configured and a successful live call shown for the assignment.

## Useful interview changes

- Add another lab value: update the model, input schema, validator, payload, React form/table and tests. Add a database migration for an existing installation.
- Change provider: implement another adapter behind `predict`, preserving the checked result contract.
- Add authentication: protect all patient routes, add ownership/access rules and make the deployment HTTPS-only before handling real patient data.
- Support longitudinal tests: separate patient identity from blood-test measurements using a patient-to-tests relationship.
