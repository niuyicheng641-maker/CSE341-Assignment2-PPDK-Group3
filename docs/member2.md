# Member 2 · Child interface and system integration

## Run locally

From the repository root on Windows with Python 3.12 and Node 22. Use a clean checkout. Load the fictional fixtures only once on a fresh database.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python backend/manage.py migrate
.\.venv\Scripts\python backend/manage.py loaddata demo_data activities
Set-Location frontend
npm ci
npm run build
Set-Location ..
.\.venv\Scripts\python backend/manage.py runserver 127.0.0.1:8046 --settings=config.demo --noreload
```

Open http://127.0.0.1:8046/login. The fictional teacher account is `teacher1` with password `Teach@12345`. Keep this demo on localhost. Rebuild after changing Vue files.

## Demonstration · about 90 seconds

1. Sign in as the teacher. Open an authorised classroom session. Tap Aiman's picture. The server changes the teacher session to a learner session. Point out the four large choices and the saved display preferences.
2. Press **Talk**. Choose **Help** and **Repeat**. Show the message to the teacher. If speech is enabled and a voice is available the browser also speaks it. Turn **Quiet** on and repeat. Messages remain visible. These requests never enter the grading API.
3. Choose **Play & learn**, then the first Mathematics activity. Answer the first question. Press **Break**. The modal blocks accidental answers, silences prompts and shows a one-minute countdown. Press **I'm ready** to return early. The answer stays selected. The timer never forces a return.
4. Finish the activity. Show stars and go to **Home → My progress**. Sign in as teacher again and open **Teacher dashboard** to check the same learner's report.

## Why the parts fit together

| Goal | Implementation | Evidence |
| --- | --- | --- |
| Usability | Avatar entry leads straight to four picture choices. A shared toolbar keeps Talk, Break and Quiet in the same place. | [Home](member2/home.png) and touch checks |
| Accessibility | Labelled buttons, native modal focus, keyboard dismissal, visible requests, speech controls and inherited display preferences | [AAC](member2/aac.png) and [break timer](member2/break.png) |
| Reliable reporting | Django grades answers and creates reward and progress rows in one transaction. The attempt UUID prevents duplicate credit on retry. | Integration test sends the same result twice and checks one record in both reports. |
| Access control | Vue checks session and role before navigation. Django verifies the active learner independently. | Backend authentication and scope tests |

Member 3 supplied login, roles and learner preferences. Member 1 supplied the Garden activities, reward logic and artwork. Member 4 supplied progress storage, counting, offline queue and teacher reports. Member 2 connected the routes and migrations, adapted avatar entry, added the child home and support tools, and connected graded results to reports.

Garden time is elapsed seconds excluding explicit breaks. Scores are converted from first-try correct answers to percentages. Existing historical attempts are not backfilled. Offline support applies to loaded activities. Login and fresh route verification need a connection. AAC shows requests locally without sending messages.

## Reproduce the checks

Run these in a second PowerShell window from the repository root. Browser testing needs Chrome and Python Playwright, and adds a fictional attempt.

```powershell
.\.venv\Scripts\python backend/manage.py test backend
.\.venv\Scripts\python backend/manage.py makemigrations --check --dry-run
npm --prefix frontend run test:member4
.\.venv\Scripts\python -m pip install playwright
.\.venv\Scripts\python scripts/test_member2_browser.py
```

The browser check covers avatar selection, home and toolbar targets at 320, 390, 768 and 1024 CSS pixels, keyboard access, AAC messages, quiet mode, a ticking break timer, answer retention, rewards, learner progress, counting and teacher dashboard access. It checks a 44 × 44 CSS pixel minimum on selected controls. These automated checks do not establish usability with children or verify speech quality on classroom devices.
