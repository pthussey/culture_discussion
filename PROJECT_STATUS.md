# Bridge workshop pilot

**Next step** — Pull the handover files on Windows and check that both working copies agree with GitHub. See [TODO.md](TODO.md).

## Current application

Windows and Cloud started from the same application commit, `e1bfbab` on `main`. The handover adds documentation only.

- [Bridge/app.py](Bridge/app.py) runs the Flask service with Waitress and SQLite. [Bridge/index.html](Bridge/index.html) contains the workshop interface.
- Participants can join by QR, invitation link or six-digit code. Bridge saves reflections before requesting Korean and English coaching together. General coaching can succeed without research citations.
- Instructors can present group notes and export responses, notes and sources to Excel.

## Verification

Cloud ran all six [pilot tests](Bridge/test_pilot.py) successfully under Python 3.12. They cover entry code rotation, the workshop flow, Excel export, feedback formats, saving through API errors and concurrent saves with request limits.

This check used simulated AI responses. It did not verify live API access, Android behavior or the state of a hosted deployment. [The workshop guide](Bridge/README.md) covers those checks. Render auto-deployment is disabled in [render.yaml](render.yaml).

## Switching devices

In the destination checkout, ask Codex to “Resume Bridge using AGENTS.md and summarize the latest handover.” Before leaving a device, ask it to “Update the handover, test, commit and push my intended changes.” Unpushed work stays on the originating machine.
