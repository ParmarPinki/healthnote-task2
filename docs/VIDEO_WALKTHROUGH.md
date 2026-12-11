# Record the Task 2 demonstration

Use your own narration and explain the code in your own words. Suggested duration: 6–9 minutes. Do not show `.env`, passwords, API keys, private browser tabs or unrelated personal data. A screen capture of the app plus editor is sufficient; use your normal recording software.

Before recording, enable Gemini, verify a successful AI-generated result, and prepare a separate empty evaluation database if your current workspace contains records. Preserve evidence already created. Never represent demo remarks as a real API response.

| Segment | Show and explain |
| --- | --- |
| 0:00–0:40 | Introduce React, FastAPI and MySQL. Explain the patient fields and educational scope. Show the live AI mode badge. |
| 0:40–2:10 | Open Task 2 verification. Show all original values. Run the ten cases against an empty database. Expand or scroll the results so the errors are legible. |
| 2:10–3:00 | Explain test 2's incomplete email, test 4's impossible November date, test 6's duplicate policy, and both errors in test 8. Show the field errors using “Try test” if useful. Do not correct the supplied data. |
| 3:00–3:50 | Open Patient records. Show six saved records. Open a detail dialog and explain the units, external AI remarks, source/model and review label. |
| 3:50–4:30 | Edit one record's email to `gokul@infocare.com`, save, and show the changed email. Explain why a contact-only edit keeps the analysis. |
| 4:30–5:00 | Delete one record through the confirmation dialog. Show the refreshed five-record list. Refresh the browser to demonstrate persistence. |
| 5:00–7:30 | In the editor, walk through `main.py`, `schemas.py`, `validation.py`, `services.py`, `models.py` and `ai.py`. Explain request validation, the database session, duplicate constraint, sanitized AI payload, external call and structured response checking. |
| 7:30–8:30 | Show `/docs` and the passing tests. Explain failure states and retry. State the missing clinical context and why the remarks are not a diagnosis. |

If an API error happens, show the visible `unavailable` state, explain its actual cause (key, quota, network, model or blocked output), correct the configuration privately, and retry. Do not edit an AI result or hide a failed request as a successful one.

Export the case results or retain `output/task2-evidence.json` for your reference. The HTTP demonstration helper can generate a reproducible evidence file but does not replace a narrated UI video. Upload the finished recording yourself and verify its intended sharing access.
