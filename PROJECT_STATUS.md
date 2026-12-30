# Culture Talk workshop pilot

[Culture Talk](https://culture-talk.onrender.com) uses a persistent 1 GB disk on Render. The old bridge-workshop service and its test disk were retired. Use the new service's instructor key and regenerate workshop links.

Windows and Codex use `ProgrammingProjects/culture_talk`. The instructor workflow opens Setup, then QR, Responses, Present and Export. Session names appear in the QR board, selectors and workbook. Existing sessions retain numeric labels. New databases start empty. Existing databases initially keep the newest session active. The session selector previews archives without switching live access. Confirmed reactivation rotates invitations and preserves responses and AI usage. Cleanup removes all inactive sessions after confirmation.

**Next step** — Run a hosted workshop rehearsal with fictional data. Use a new named session and its invitations. See [TODO.md](TODO.md).

## Current application

- [culture_talk/app.py](culture_talk/app.py) runs the Flask service with Waitress and SQLite. [culture_talk/index.html](culture_talk/index.html) contains the workshop interface.
- Participants can join by QR, invitation link or six-digit code. Culture Talk saves reflections before requesting Korean and English coaching together. General coaching can succeed without research citations.
- Instructors can present group notes and export responses, notes and sources to Excel.
- Participant setup uses two searchable country fields. Include `culture_talk/countries.json` when syncing. Existing country values remain comparison countries. Excel exports show both countries in columns D and E.
- Coaching now requests a candid appraisal, a cautious comparison and two concrete steps. A local live request returned bilingual feedback. The country comparison still needs review for overgeneralization.
- After feedback, participants discuss three questions in step 04 and select one presenter in 05. The local walkthrough verified that only the presenter sees step 06, including the heading, instructions and notes editor. Offline tests cover conflicting presenter claims and transfer.

## Verification

All ten offline tests passed on Python 3.12 with simulated AI, including first launch, reactivation, stale cleanup requests, retained current data, restart and named Excel exports. Local browser checks verified independent Korean and English country searches and the five views, named session creation, joining without refreshing an already-open entry screen and cancelling cleanup. The fresh local preview was reset to an isolated empty database and verified in Setup with the other four views disabled. An offline migration rehearsal from d0a2fa3 preserved the active session, PIN and invitation. Blueprint sync can provision resources even when code auto-deployment is disabled.

## Switching devices

In the destination checkout, ask Codex to “Resume Culture Talk using AGENTS.md and summarize the latest handover.” Before leaving a device, ask it to “Update the handover, test, commit and push my intended changes.” Unpushed work stays on the originating machine.
