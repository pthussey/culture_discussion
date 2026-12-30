# Culture Talk workshop pilot

Windows verified clean main against origin at 2a79143. The interface, Excel exports and application directory were renamed. Keep bridge.db and browser storage keys for continuity.

**Next step** — GitHub and Windows origin now use pthussey/culture_talk. Render follows the renamed repository. The Blueprint now requests a new culture-talk Starter service with a fresh 1 GB disk. Verify the assigned URL, instructor access and API configuration before retiring bridge-workshop. See [TODO.md](TODO.md).

## Current application

- [culture_talk/app.py](culture_talk/app.py) runs the Flask service with Waitress and SQLite. [culture_talk/index.html](culture_talk/index.html) contains the workshop interface.
- Participants can join by QR, invitation link or six-digit code. Culture Talk saves reflections before requesting Korean and English coaching together. General coaching can succeed without research citations.
- Instructors can present group notes and export responses, notes and sources to Excel.

## Verification

Windows ran all six [pilot tests](culture_talk/test_pilot.py) successfully under Python 3.12. They cover entry code rotation, the workshop flow, Excel export, feedback formats, saving through API errors and concurrent saves with request limits.

This check used simulated AI responses. It did not verify live API access, Android behavior or hosted workshop flows. Render triggered a Blueprint deployment at cfcbaf6 after the build and start paths changed. Verified the Culture Talk page title at https://bridge-workshop.onrender.com. The requested culture-talk hostname returned Not Found. [The workshop guide](culture_talk/README.md) covers those checks. Code auto-deployment is disabled in [render.yaml](render.yaml).

## Switching devices

In the destination checkout, ask Codex to “Resume Culture Talk using AGENTS.md and summarize the latest handover.” Before leaving a device, ask it to “Update the handover, test, commit and push my intended changes.” Unpushed work stays on the originating machine.
