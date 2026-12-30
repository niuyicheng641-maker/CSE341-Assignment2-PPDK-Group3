# Member 2 · Child interface and system integration

[Integrated classroom](https://ppdk-learning-garden-g3.vercel.app/login) · [Project README](../README.md) · [Screenshots](screenshots/README.md) · [Checks](testing/README.md)

## Run locally

For the extracted submission ZIP on Windows, run `START-CLASSROOM.cmd` and use the address it prints. On the first run it creates a separate local database and may need the internet to install dependencies. The included frontend is already built. For source development use the commands below.

From the repository root on Windows with Python 3.12 and Node.js 24. Use a clean checkout. Load the fictional fixtures only once on a fresh database.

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

For the manual setup open http://127.0.0.1:8046/login. The fictional teacher account is `teacher1` with password `Teach@12345`. Keep this demo on localhost. Rebuild after changing Vue files.

## Finding the child screens

A green **Signed in as Cikgu Aisyah** message means the demo login succeeded. The [classroom screen](member2/signed-in.png) stays on the same URL so the teacher can decide what to do next.

- **Enter avatar selection** opens the learner pictures when a session is already active.
- **Open authorised classroom session** appears when no classroom is active. It opens the session and takes you to the same pictures.
- **Teacher dashboard** shows progress and display settings.
- **Restart classroom** replaces an active session and signs existing learners out. Skip this when entering an existing classroom.

Select Siti for the [colourful home](member2/tablet.png) or Aiman for the [high contrast home](member2/home.png).

## Short live demonstration

1. Sign in and use the first green classroom button. Tap Siti for the standard theme or Aiman for high contrast. The server changes the teacher session to a learner session. Point out the four large choices and the saved display preferences.
2. Press **Talk**. Choose **Help** and **Repeat**. Show the message to the teacher. If speech is enabled and a voice is available the browser also speaks it. Turn **Quiet** on and repeat. Messages remain visible. These requests never enter the grading API.
3. Choose **Play & learn**, then the first Mathematics activity. Answer the first question. Press **Break**. The modal blocks accidental answers, silences prompts and shows a one-minute countdown. Press **I'm ready** to return early. The answer stays selected. The timer never forces a return.
4. Finish the activity. Show stars and go to **Home → My progress**. Return through **Home → Teacher tools → Teacher sign in**. Open **Teacher dashboard** and check the same learner’s report.

## Why the parts fit together

| Goal | Implementation | Evidence |
| --- | --- | --- |
| Usability | Avatar entry leads straight to four picture choices. A shared toolbar keeps Talk, Break and Quiet in the same place. | [Home](member2/home.png) and touch checks |
| Accessibility | Labelled buttons, native modal focus, keyboard dismissal, visible requests, speech controls and inherited display preferences | [AAC](member2/aac.png) and [break timer](member2/break.png) |
| Reliable reporting | Django grades answers and creates reward and progress rows in one transaction. The attempt UUID prevents duplicate credit on retry. | Integration test sends the same result twice and checks one record in both reports. |
| Access control | Vue checks session and role before navigation. Django verifies the active learner independently. | Backend authentication and scope tests |

Member 3 supplied login, roles and learner preferences. Member 1 supplied the Garden activities, reward logic and original artwork. Member 2 added the new illustration set and simplified learner progress view. Member 4 supplied progress storage, counting, offline queue and teacher reports. Member 2 connected the routes and migrations, adapted avatar entry, added the child home and support tools, and connected graded results to reports.

Garden time is elapsed seconds excluding explicit breaks. Scores are converted from first-try correct answers to percentages. Existing historical attempts are not backfilled. Offline support applies to loaded activities. Login and fresh route verification need a connection. AAC shows requests locally without sending messages.

The local integration connects [the Garden reward reader](../backend/services/rewardService/reporting.py) to both reports. Grading and storage share the original attempt ID. Badge names come from [one catalogue](../database/garden_badges.json). The three levels of an activity count toward the same badge. Count the dots is additional practice without Garden stars.

[Current activity picker](member2/catalogue.png) · [Teacher report](member2/teacher-report.png) · [Hosting instructions](deployment.md)

## Reproduce the checks

Run these in a second PowerShell window from the repository root. Browser testing needs Chrome and Python Playwright, and adds a fictional attempt.

```powershell
.\.venv\Scripts\python backend/manage.py test backend
.\.venv\Scripts\python backend/manage.py makemigrations --check --dry-run
npm --prefix frontend run test:member4
.\.venv\Scripts\python -m pip install playwright
.\.venv\Scripts\python scripts/test_sign_in.py
.\.venv\Scripts\python scripts/test_member2_browser.py
```

The browser check covers avatar selection, home and toolbar targets at 320, 390, 768 and 1024 CSS pixels, keyboard access, AAC messages, quiet mode, a ticking break timer, answer retention, rewards, learner progress, counting and teacher dashboard access. It checks a 44 × 44 CSS pixel minimum on selected controls. These automated checks do not establish usability with children or verify speech quality on classroom devices.

## Quality evidence for the presentation

The [recorded measurements](member2/quality.json) came from a local Chrome run using fictional data. The timings describe one device and ten interactions with the first Mathematics question.

| Attribute | What to show | Observed result |
| --- | --- | --- |
| Usability | Select a [learner picture](member2/avatars.png) and compare [phone](member2/phone.png) with [tablet](member2/tablet.png). | Four large destinations, consistent picture and name, and teacher controls tucked under Teacher tools. The selected controls passed the 44 CSS pixel minimum in both dimensions. |
| Accessibility | Compare the [standard board](member2/tablet-talk.png) with [high contrast](member2/aac.png). Use Enter and Escape, then ask for Help in Quiet mode. | The message stays visible with sound off. Escape returns focus to Talk. The browser tests also check the layout at 28 px. |
| Reliability | Open [Count together](member2/activities.png), disconnect, try Home and use Talk, then finish offline. Reconnect. | The exercise remained open. One pending attempt became one matching [progress](member2/progress.png) record, with zero pending after sync. One question required a retry, giving 2/3 first-try answers and 67%. |
| Performance | Prepare the audio context when an exercise starts. Measure the answer event through to the selected state at the next animation frame and to the oscillator start call. | Median 9.5 ms and maximum 11.2 ms to the frame callback. Median 0.3 ms and maximum 2.5 ms to audio scheduling. These are browser timings. Screen presentation and physical speaker latency require separate measurement. |
| Extensibility | Open the backend test named test_extension in test_learning.py. | A new exercise saved with a distinct code and the original both returned rewards using the same API. The catalogue has a fallback picture for unfamiliar activity codes. |
| Security and integrity | Show test_scope and test_progress_bridge. | A different learner ID and a teacher submission were denied. Replaying a valid completion produced one record across learner and teacher reports. |

The automated scan used axe-core 4.14.1 with WCAG 2.0 and 2.1 A and AA tags on seven screens. It reported zero automatic violations and flagged the login, avatar and progress screens for colour review. A follow-up [contrast spot check](member2/contrast-readings.json) compared computed foreground colours with the most frequent non-foreground pixel in three sampled rows at 1024 × 768. The small welcome label reached 5.12 to 1, the large green title reached 3.96 to 1 and the decorative progress star against Aiman’s dark background reached 12.85 to 1. The number of stars is also written in text. These samples cover one viewport. They do not certify conformance or replace tests with learners.

### Design decisions

[W3C cognitive accessibility guidance](https://www.w3.org/WAI/WCAG2/supplemental/patterns/o1p07-icons-used/) informed the pairing of clear pictures with labels. [ASHA's AAC practice portal](https://www.asha.org/practice-portal/professional-issues/augmentative-and-alternative-communication/) describes the importance of symbol size, display organization and individual needs. The board preserves the same reading order across screen sizes. The layout changes from three to two columns on narrow screens. The six requests are prototype choices for review with teachers and learners. The pictures are custom AI-generated illustrations, not a standardized clinical symbol library.

The child view shows completed activities and practice counts. Open **View detailed results** to see score, time and records. Use **Home → Teacher tools → Teacher sign in** to return to teacher mode.

### Repeat the offline, timing and accessibility checks

With the local server running, use the following from the repository root. axe-core is a test dependency only. The test writes screenshots and measurements and adds one fictional result.

```powershell
npm install --no-save --no-package-lock --ignore-scripts axe-core@4.14.1
.\.venv\Scripts\python scripts/check_quality.py
```

The test uses a fresh browser context, the Aiman fixture and the default exercise answers. The 28 px check simulates enlarged home text by setting the learner font variable in the test browser. A new run will give different timings. For a classroom trial, ask the learner to find their picture, request help and resume a break. Observe whether assistance is needed. Record only actual observations and avoid collecting identifying information.
