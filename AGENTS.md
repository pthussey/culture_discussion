# Working on Culture Talk

## Resume on Windows or in Cloud

1. Run `git status -sb` and `git remote get-url origin`. The shared repository is `pthussey/culture_talk`. The usual branch is `main`. Respect any feature branch already in use.
2. When online, run `git fetch origin` and check `git branch -vv`. For a handoff on clean, tracking `main`, run `git pull --ff-only`. If local changes, diverging commits or a different branch complicate the handoff, explain what differs and preserve the work. Never force a sync by resetting, stashing or force-pushing.
3. Read [the handover](PROJECT_STATUS.md) and [open tasks](TODO.md) after syncing. Check recent commits for work since the handover. Follow the user's current request.

## Run the offline checks

Use Python 3.12 from the repository root. On Windows follow [Local testing](culture_talk/README.md#local-testing). In Linux Cloud, create a virtual environment on first use and refresh packages when requirements change.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r culture_talk/requirements.txt
.venv/bin/python culture_talk/test_pilot.py
```

If using uv instead, run `uv venv --python 3.12 .venv` on first use and `uv pip install -r culture_talk/requirements.txt`. Run the same test command. For Windows use `.venv\Scripts\python culture_talk/test_pilot.py`.

Keep keys, local databases, exports and participant content out of commits and handovers. Use fictional data. Offline tests simulate AI calls. Live AI checks can incur charges. Keep Render deployments separate from Git sync.

## Work on workshop features

- The Windows checkout is `ProgrammingProjects/culture_talk`. Run commands from the repository root. The nested `culture_talk/` directory contains the app. Both country selectors and server validation use `culture_talk/countries.json`.
- Use a temporary database for rehearsals. Exercise both a fresh start and existing sessions when changing storage. The active session can be older than the latest one created. Verify that archive cleanup preserves it.
- For interface changes, review the Korean and English text together. Check the participant and presenter views separately, including step 06 after a reload.
- For Present changes, use distinct numbered bilingual paragraphs to check page boundaries. Verify short and empty notes, resizing, keyboard navigation, disabled Next on the last page and return to the selected group. Keep reflections and presenter notes in their original language. Only AI coaching is bilingual by default.

## Release and verification

- Record projector readability separately from browser layout checks. The venue rehearsal is optional and can wait until the instructor has access to the hall.

- GitHub and Render can be on different commits. Record the last verified application deployment in PROJECT_STATUS.md. Documentation-only changes do not need a deployment.
- For an authorized deployment, check the existing `culture-talk` service, branch and commit. Preserve the persistent disk and private environment settings. Code auto-deploy is off, but a change to `render.yaml` can trigger a Blueprint sync.
- Verify the deployment result, [database health](https://culture-talk.onrender.com/healthz), participant entry and instructor Setup. Distinguish simulated AI tests, live requests and user-reported results in the handover.

## Hand off to the next device

- After substantive work, update PROJECT_STATUS.md with what changed, checks run, limitations and the next step. Keep TODO.md current. Avoid editing these files solely to record a pull.
- Review `git status -sb` and the diff. Stage only intended files. When asked to sync work back, commit, push the current agreed branch and verify its remote commit. Report the branch, commit and any work that remains local.
- Git carries committed files. Recreate dependencies and supply private settings separately on each machine.
