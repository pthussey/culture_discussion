# Culture Talk workshop pilot

[Culture Talk](https://culture-talk.onrender.com) runs on Render from d0a2fa3 with a fresh 1 GB disk. The old bridge-workshop service and its test disk were retired. Use the new service's instructor key and regenerate workshop links.

Windows now uses `ProgrammingProjects/culture_talk` and GitHub `pthussey/culture_talk`. The local database checksum matched after moving. The old empty Bridge directory was locked during cleanup.

**Next step** — Open the new checkout in Codex and verify Cloud's remote. See [TODO.md](TODO.md).

## Current application

- [culture_talk/app.py](culture_talk/app.py) runs the Flask service with Waitress and SQLite. [culture_talk/index.html](culture_talk/index.html) contains the workshop interface.
- Participants can join by QR, invitation link or six-digit code. Culture Talk saves reflections before requesting Korean and English coaching together. General coaching can succeed without research citations.
- Instructors can present group notes and export responses, notes and sources to Excel.

## Verification

Windows ran all six [pilot tests](culture_talk/test_pilot.py) successfully under Python 3.12. They cover entry code rotation, the workshop flow, Excel export, feedback formats, saving through API errors and concurrent saves with request limits.

The rebuilt Windows Python 3.12 environment passed pip check and the six offline tests with simulated AI. Separately, the live instructor test returned Korean and English coaching for one fictional reflection. The join page loaded and /healthz passed after retirement. Android and a full hosted workshop remain untested. Blueprint sync can provision resources even with code auto-deployment disabled.

## Switching devices

In the destination checkout, ask Codex to “Resume Culture Talk using AGENTS.md and summarize the latest handover.” Before leaving a device, ask it to “Update the handover, test, commit and push my intended changes.” Unpushed work stays on the originating machine.
