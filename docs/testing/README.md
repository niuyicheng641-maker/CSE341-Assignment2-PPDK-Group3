# Verification and demo guide

[Project overview](../../README.md) · [Try a lesson](../../README.md#try-a-lesson) · [Screenshots](../screenshots/README.md) · [Architecture](../architecture/README.md)

## Local demo account

The following fictional account belongs to the local classroom fixture. Use it only on the loopback server. The [hosted classroom](https://ppdk-learning-garden-g3.vercel.app/login) has a separate teacher login. The group provides that account privately.

| Username | Password |
| --- | --- |
| `teacher1` | `Teach@12345` |

After signing in, select **Open authorised classroom session** or **Enter avatar selection**. The signed-in controls and login form share the same URL. Siti has the standard theme. Aiman has high contrast. To change roles, open **Home → Teacher tools → Teacher sign in** and enter the teacher credentials again.

## Check the integrated classroom

Use a fictional learner and note how many results are already present. Earlier sessions can add to a learner’s totals. Compare the latest attempt in both views.

| Action | Expected evidence |
| --- | --- |
| Sign in, open a classroom and select Siti. Request the dashboard as a learner in the authorisation test. | The server returns HTTP 403. A signed-out request returns 401. Neither response contains the class list. |
| Turn on Quiet. Open Talk and choose Help. | The teacher can read the request without speech. Closing the board returns focus to Talk. |
| Start Count together. Give one wrong answer, correct it and get the other two right on the first try. | The retry helps the learner finish. Only first attempts count, so the score is 2 ÷ 3, rounded to 67%. |
| Select an answer, open Break and return using **I'm ready**. | The answer stays selected and the activity clock excludes the break. Reaching zero never forces a return. |
| Disconnect after the exercise loads. Finish offline, then reconnect with the same tab open. | Stars stay pending while disconnected. The queue drains after reconnection. The attempt appears once, including after a retry with the same ID. |
| Sign back in as the teacher. Compare Siti’s latest entry with My progress. | The two records have matching identifiers and active time in the API. Both screens show the 67% result and two stars. Number Star unlocks once per activity. |
| Open Aiman’s profile. Open Talk with the keyboard and press Escape. | The same board uses high contrast. Focus returns to Talk. |

To check extensibility without changing the shared classroom, run the local [catalogue tests](../../backend/tests/test_learning.py). The First letters test starts with six activities and adds all three levels of the seventh through the fixture. The existing screen and grading service still work. The distributed classroom already has all seven.

## Automated tests

From a Git checkout on Windows, follow [Run locally](../../README.md#run-locally) once. The bootstrap step prepares `.classroom-venv` and the frontend install step prepares the test dependencies. Run these commands from the repository root.

```powershell
.\.classroom-venv\Scripts\python.exe backend/manage.py test backend
.\.classroom-venv\Scripts\python.exe backend/manage.py makemigrations --check --dry-run
npm.cmd --prefix frontend run test:member4
npm.cmd --prefix frontend run typecheck
```

The integrated run passed **50 Django tests** and **10 queue and CSV tests**. Look for the following in particular.

- [Authorisation](../../backend/tests/test_auth_api.py) checks teacher and learner scope, session expiry and sign-out.
- [Learning](../../backend/tests/test_learning.py) checks catalogue extension, first-try scores, badge rules, consistent reports and duplicate submissions.
- [Progress and reporting](../../backend/tests/test_member4.py) checks learner isolation, practice records, replay and reporting.
- [Hosted setup](../../backend/tests/test_deployment.py) checks required configuration, classroom provisioning and protection of existing data.
- [Queue and CSV](../../frontend/tests/queue.test.ts) checks retry behaviour, isolation and exports.

## Reproduce the browser measurements

Use a disposable copy with only the supplied fictional data. The browser scripts create attempts and may change preferences. Run the launcher first. The commands below assume the printed address uses port 8050, and Chrome is installed. Update the port if the launcher chooses a different one.

```powershell
$env:PPDK_URL = "http://127.0.0.1:8050"
$env:BASE_URL = $env:PPDK_URL
$env:EVIDENCE_DIR = Join-Path $env:TEMP ("ppdk-check-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $env:EVIDENCE_DIR | Out-Null
.\.classroom-venv\Scripts\python.exe -m pip install playwright
npm.cmd install --no-package-lock --no-save --ignore-scripts --prefix $env:EVIDENCE_DIR axe-core@4.14.1
$env:AXE_JS = Join-Path $env:EVIDENCE_DIR "node_modules\axe-core\axe.min.js"
.\.classroom-venv\Scripts\python.exe scripts/test_sign_in.py
.\.classroom-venv\Scripts\python.exe scripts/test_member2_browser.py
.\.classroom-venv\Scripts\python.exe scripts/check_quality.py
```

For the [practice queue and teacher export checks](../../scripts/test_member4_browser.py), start a separate fresh classroom. Set `BASE_URL` to its printed origin, `CHROMIUM_PATH` to the installed Chrome executable and `CHECK_PRODUCTION_CACHE` to `1`. Then run `.\.classroom-venv\Scripts\python.exe scripts/test_member4_browser.py`.

## What the measurements establish

The [saved Chrome run](../member2/quality.json) records ten answer events and seven accessibility scans. The [measurement script](../../scripts/check_quality.py) times the browser callbacks, including the selected answer state at the next animation frame.

| Metric | Median | Maximum |
| --- | --- | --- |
| Click to next animation-frame callback | 9.5 ms | 11.2 ms |
| Click to audio scheduling | 0.3 ms | 2.5 ms |

Physical display and speaker latency were outside this measurement. The times vary by device and load. Touch and keyboard checks covered selected targets of at least 44 × 44 CSS pixels across 320, 390, 768 and 1024 pixel viewports.

axe-core 4.14.1 reported zero automatic violations on the seven tested screens. It flagged contrast on sign-in, avatar selection and progress for review. The [sampled colours](../member2/contrast-readings.json) cover one viewport. A supervised evaluation with intended learners is still needed to assess comprehension and comfort.
