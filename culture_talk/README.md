# Culture Talk workshop pilot

## Render deployment

1. Push the prepared revision to GitHub. Check that the repository root contains `render.yaml` and the `culture_talk` directory. Keep databases, instructor keys and API keys out of Git.
2. In Render choose **New → Blueprint**, connect this repository and select the prepared branch. Use the root `render.yaml`. Review the paid Starter service and 1 GB disk charges before applying. Enter `OPENAI_API_KEY` privately when prompted.
3. The Blueprint uses Python 3.12, Flask and Waitress. It runs one instance with `DB=/var/data/bridge.db`. A new disk starts with no sessions. Create the first named session in Setup to enable QR, Responses, Present, Export and Test AI. Keep the disk mounted across restarts. Code auto-deployment is disabled. Deploy new revisions manually outside workshops.
4. Once live, visit the service URL with `/healthz` appended. Expect `{"ok":true}`. This checks database access only. Retrieve the generated `INSTRUCTOR_KEY` from the service environment privately. It differs from the local instructor key.
5. Open the hosted HTTPS address, select **Instructor**, sign in, create a session if necessary and open **Setup → Test AI**. This sends a fictional reflection. Each test consumes one request and may incur API charges. Both **Feedback and Suggestions** and feedback with citations count as success. Web search is optional. Culture Talk omits a separate research section when citations are missing.
6. If the test fails, check the key and model permissions, credit balance and rate limits. Change `MODEL` before retirement and retest with a model supporting Responses API web search.

## Phone rehearsal

- In **Setup**, name the new session (up to 80 characters). Separate scenarios with a line containing only `---`. Set the group count and check each assignment. Select **Start new session** to open **QR** with the session name, invitation and six-digit code. Participants already on the join page can enter the new code without refreshing. Previous responses remain archived and the old invitation stops working.
- Open **Instructor → QR → Full screen** on the hosted site. Participants can scan the QR or visit the displayed address and enter the six digits, including any leading zeros. Use **Exit full screen** to restore the dashboard.
- **Copy invitation link** copies the complete URL for your messenger. Keep the `#join=` portion intact. If copying is blocked, copy the selected text manually. The link and QR bypass manual entry. Share only with attendees.
- Starting a new session invalidates both previous invitations and numeric codes. Restarting the service preserves them. After 30 incorrect guesses within one minute, manual entry pauses across the workshop until attempts age out. QR and direct links continue to work. Anyone with the code or link can join. Start a fresh session after class to retire the shared invitation.
- Try Wi-Fi and cellular with separate browsers. Check group assignment, Korean and English country searches, submission and reload. Use the same browser profile to recover a response. Group, scenario, both countries and function lock after saving.
- Save presenter notes on one phone, then refresh **Present** and select that group. Stop projecting before opening **Responses** or entering secrets. Verify the response remains after a test restart before the workshop.
- Test a small simultaneous batch. Stagger larger groups if API responses are slow. The local automated tests simulate API responses and cannot predict network latency or provider limits.

## Data and usage

In the instructor dashboard, choose a named session or **All sessions** in **Export**, then select **Download Workshop Data**. Wait for feedback and presenter notes to finish saving first. Open the downloaded Excel file and verify **Responses**, **Presenter notes** and **Sources** before deleting any hosting resources. Match rows using session, group and response ID. The workbook contains private text and is unencrypted. Keep it in restricted storage. It includes the latest saved responses, not earlier revisions or unsaved drafts. It is a report and cannot restore the application database.

Use **Select session** to review archived responses, notes and exports. Selecting a session does not change who can join. To reopen it, choose **Reactivate session** and confirm. Share the new QR link and six-digit code. Previous invitations expire. Saved work and AI usage stay with the session.

After checking the workbook, use **Setup → Delete previous sessions** to remove all archived sessions, including responses, presenter notes, scenario assignments and invitations. The confirmation shows how many sessions will be removed and which session stays active. Cancel to keep everything. The active session is always preserved, even if it was created before the other sessions. To retire the most recent workshop, start the next session first.

The service saves reflections before requesting feedback. A revision replaces the previous response. With AI enabled, wait 15 seconds between saves from one browser. The default `AI_SESSION_LIMIT` is 200 attempted AI requests including tests and failures. After the limit, responses still save without feedback. This is a request count, not a dollar limit. Monitor provider usage.

Participants select **모국 / Home Country** and **비교 국가 / Comparison Country** using English or Korean search. Both fields use `countries.json`. The original country is the comparison country. Older responses have a blank home country in Excel until the participant supplies it on a later save.

The coaching prompt asks for a brief appraisal, a tentative workplace comparison and two practical actions in each language. It allows uncertainty and same-country comparisons. Check local team preferences before applying advice.

Obtain approval before sending workshop material to OpenAI. Group, scenario, home and comparison countries, subsidiary type and reflection go to the API when enabled. Presenter notes remain on the server. Omit confidential and personal details. Archives persist until removed. Plan backups and retention, and clear site data on shared devices after the workshop.

## Local testing

From the repository root in PowerShell with Python 3.12, install dependencies once. Set a private instructor key for the server process and keep it available for login. Leave OPENAI_API_KEY unset for offline testing.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r culture_talk/requirements.txt
.venv\Scripts\python culture_talk/test_pilot.py
$env:INSTRUCTOR_KEY = Read-Host "Instructor key (16+ characters)" -MaskInput
.venv\Scripts\python culture_talk/app.py
```

Open http://127.0.0.1:8000 unless PORT is set. Local mode binds only to loopback. Use the hosted address for phones.
