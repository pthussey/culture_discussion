# Bridge workshop pilot

Run from this folder with Python 3.12 on a trusted computer.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
export INSTRUCTOR_KEY="$(python -c 'import secrets;print(secrets.token_urlsafe(32))')"
echo "$INSTRUCTOR_KEY"
python app.py
```

Keep the printed key private. Open http://localhost:8000 for testing. The server listens on all interfaces. Phones need a reachable address. For a workshop, host one process behind an HTTPS reverse proxy at the domain root with persistent writable storage. Set INSTRUCTOR_KEY as a stable random server secret, PORT if needed and DB to a persistent SQLite file path. Restrict access to the training network and apply rate and spending limits before enabling AI. Never serve the folder directly.

Set OPENAI_API_KEY via your server's secret manager to enable OpenAI Responses with web search. MODEL defaults to gpt-4.1-mini. Check current model and tool access and test citations before class. The reflection, case, group, country and function are sent to OpenAI. Get corporate approval first. Presenter notes stay on the server. Without cited results the app saves the reflection and reports unavailable feedback. A save retries AI and replaces the previous reflection.

1. Open the reachable URL on the instructor computer. Enter Instructor with the key before projecting. Setup creates a fresh session, closing the previous one. Enter each scenario in any language, separating entries with a line containing only three hyphens. Configure groups before inviting participants.
2. Show QR for the current session. It encodes the address used by the instructor. Never project localhost. Each participant uses a separate browser profile with storage enabled. One response per browser per session. Group, scenario, country and function lock on first save. Reload to join a new session.
3. One volunteer per group checks Presenter and explicitly saves notes. Unchecking releases the role and removes shared notes. Use Refresh and select numbered buttons under Present. A dot indicates notes. Responses contains private individual entries. Stop projecting before opening that tab.
4. Archives remain in the database until removed. Define retention, access and backup procedures before training. No name or identity verification is collected. Clear browser storage on shared devices after use.
