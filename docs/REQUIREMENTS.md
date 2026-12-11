# Task 2 requirement mapping

| Brief condition | Implementation / evidence |
| --- | --- |
| Python backend | FastAPI routes in `backend/app/main.py` and service layer in `services.py`. |
| Chosen frontend | React with Vite and reusable components. |
| Chosen database | MySQL 8.4 with SQLAlchemy/PyMySQL; no SQLite fallback. |
| Full name, DOB, email, glucose, haemoglobin, cholesterol, remarks | MySQL model, typed API input and React form/table/detail. |
| Create, read, update, delete | REST endpoints and working UI actions. |
| Clean and efficient navigation | Sidebar, patient search, review filters, record detail dialog and explicit errors. |
| Validate email | Domain suffix required; missing `@`, empty labels and malformed local parts rejected. This is syntax validation, not mailbox verification. |
| Validate DOB | Real calendar date, zero-padded day/month, not later than today's date. |
| Date shown as dd/mm/yyyy | UI/API output uses slashes; PDF's dot-separated inputs are additionally accepted. MySQL stores a DATE. |
| Numeric blood values | Positive finite numeric input with at most 6 decimal places; booleans, NaN, infinity and malformed numbers rejected. Unit labels are fixed. |
| Persistent storage | Commit to MySQL; Docker named volume; tests read commits in another DB session. |
| External AI/Health API | Server-side Gemini `generateContent`; requires the user's private API key and successful live verification. |
| Predict possible condition/risk | Prompt asks for cautious possible glucose, anaemia and lipid-related concerns from the values. No definitive diagnosis or fabricated risk percentage. |
| Remarks field | Saved remarks displayed in record details and excerpted in the patient table, with source/status. |
| Exact ten original inputs | `data/task2_cases.json`, available in the verification screen. |
| Explain errors | Per-field responses; tests 2, 4, 6 and 8 explained in README and recording guide. |
| List created records | Patient directory and API. Six valid unique records from an empty DB. |
| Edit one email | Form permits `gokul@infocare.com`; HTTP demonstration edits Prem Kumar. |
| Delete one, list again | Confirmation dialog and refreshed directory; HTTP demonstration deletes Sam Kerr. |
| API and integration code walkthrough | `CODE_WALKTHROUGH.md`, source and recording guide. |
| GitHub organization and no secrets | Structured source, lockfile, `.gitignore`, `.dockerignore`, `.env.example`, random local credentials. A repository still needs to be published to the user's account. |
| Candidate information and job conditions | Blank personal-information form; the candidate must review the linked job description and attest to their own eligibility. |
| Video | Shot-by-shot recording guide supplied. The candidate must record their own explanation and live API demonstration. |

## Decisions to explain in the interview

- The brief does not mandate a duplicate policy. This app rejects identical normalized full name + birth date, including test 6, using both an application check and a MySQL uniqueness constraint.
- Tests with invalid input never call AI or create a database record. Test 8 returns both errors in one response.
- The fixture dates are not altered to make invalid records valid. Dot-to-slash formatting preserves valid calendar dates; `31.11.2001` remains invalid.
- Email edits do not consume AI quota. Changes to the information used by the prediction (birth date or labs) regenerate remarks.
- If an external service fails, valid data is retained with an explicit failure status. There is no hidden substitute prediction.
- Demo remarks are rule-based and clearly marked. They demonstrate the software workflow and do not count as external AI integration evidence.
