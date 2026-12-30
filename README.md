![Learning Garden · PPDK USM · Group 3](docs/screenshots/learning-garden.png)

# PPDK Digital Learning Platform

**CKS221 / CSE341 · Software Architecture and Design · Assignment 2 · Group 3**

[Open Learning Garden](https://ppdk-learning-garden-g3.vercel.app/login) · [Run locally](#run-locally) · [Screenshots](docs/screenshots/README.md) · [Architecture](docs/architecture/README.md) · [Test evidence](docs/testing/README.md) · [Team](#group-3)

Learning Garden lets children at PPDK USM practise everyday skills on a shared tablet or smartboard. A teacher opens the classroom. Each learner chooses a picture and gets their own text size, contrast and speech settings. The teacher can then review the same results the child sees.

> **Classroom access**
>
> The hosted site uses a separate teacher account shared privately with the group and assessor. To explore the prototype on your own computer, use the [local account](docs/testing/README.md#local-demo-account). All learner profiles are fictional.

## Try a lesson

Follow Siti through **Count together** to see how a single answer history becomes a reward and a teacher report.

1. **Open the classroom.** Sign in and choose **Open authorised classroom session**. If a session is already active, choose **Enter avatar selection**. Select Siti’s panda.
2. **Communicate without speech.** Turn on **Quiet**, choose **Talk → Help**, and read the request. Close the board and select **Play & learn → Start → Count together**.
3. **Pause and resume.** Give a wrong answer on the first question, then correct it. Press **Break** and return with **I'm ready**. The selected answer is still there. Answer the last two questions correctly on the first try.
4. **Compare both reports.** Check **My progress**, then go to **Home → Teacher tools → Teacher sign in**. Sign in again and open Siti’s report from **Teacher dashboard**.

Two correct first tries out of three give **67% and two stars**. Finishing this activity for the first time also unlocks **Number Star**. Compare the latest attempt if the classroom already has results.

![Siti’s home with four picture choices and persistent Home, Talk, Break and Quiet controls](docs/member2/tablet.png)

[Talk board](docs/member2/tablet-talk.png) · [High contrast](docs/member2/aac.png) · [Break timer](docs/member2/break.png) · [Reward](docs/screenshots/number-star.png) · [Learner progress](docs/screenshots/learner-progress.png) · [Teacher report](docs/member2/teacher-report.png)

## How the architecture supports quality

The Vue interface sends the answer history to Django. The server checks the active learner, grades the first selections and commits the attempt, reward and progress row together. Each submission carries an ID so a retry after a dropped connection can return the original result.

[View the system diagram](docs/architecture/classroom.svg) · [Trace one attempt through the 4+1 views](docs/architecture/README.md) · [Read the API contract](docs/api.md)

| Quality attribute | Design decision | Observable result |
| --- | --- | --- |
| Accessibility | [Picture requests](frontend/child/Support.vue) work independently of audio. Each learner has saved preferences. | In Quiet mode, Help still displays “Please help me.” Escape returns keyboard focus to Talk. |
| Usability | [The activity clock](frontend/child/useActivityClock.ts) pauses while the break screen is open. | Returning keeps the selected answer. The countdown never forces a learner back into the exercise. |
| Security | [Django checks roles and sessions](backend/services/loginService/authorization.py) on protected requests. | The teacher can open the dashboard. A signed-out request receives 401 and a learner receives 403. |
| Modifiability | [The catalogue](database/seed/activities.json) supplies the questions to a shared screen and grader. | [An automated test](backend/tests/test_learning.py) adds First letters at three levels. All 18 existing sets stay unchanged, bringing the total to 21. |
| Reliability | [The offline queue](frontend/activityPages/client.ts) retries the original ID. [The grading service](backend/services/activityService/activities.py) saves the result in one transaction. | Finishing a loaded lesson offline creates one pending attempt. Reconnecting and replaying it awards credit once. |
| Performance | The interface gives feedback locally while Django handles the final submission. | Across ten [local interactions](docs/member2/quality.json), the next animation-frame callback took at most 11.2 ms. Scheduling audio took at most 2.5 ms. |

**Verification** · 50 Django tests and 10 queue and CSV tests passed. The [verification guide](docs/testing/README.md) includes the commands, expected results and measurement limits.

**Scope** · Sign-in and loading a new exercise need a connection. Keep the loaded tab open until pending results sync. The timings measure browser callbacks and audio scheduling. Physical screen and speaker delay and usability with children in a classroom still need evaluation.

## Run locally

**Windows submission ZIP** · Extract the whole archive and double-click [START-CLASSROOM.cmd](START-CLASSROOM.cmd). The ZIP includes the built interface. Install Python 3.12 first. The first launch may need internet access for dependencies.

**Git checkout** · With Python 3.12 and Node.js 24 installed, run these commands from the repository root in PowerShell.

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
python scripts/run_classroom.py --bootstrap
```

Open the address printed in the terminal, normally `http://127.0.0.1:8050/login`. Use the [fictional local teacher account](docs/testing/README.md#local-demo-account). Press `Ctrl+C` to stop the server. Local progress stays in SQLite.

The [Vercel deployment](docs/deployment.md) serves the Vue interface and Django API on the same origin. PostgreSQL stores the hosted classroom separately from the local data.

## Group 3

| Member | Contribution to the prototype |
| --- | --- |
| **1 · Sang Jianing** | [Learning and rewards](README-Member1.md). Exercise catalogue, difficulty levels, first-try grading, stars and badges. |
| **2 · Rakesh Reddy Bakkireddy** | [Child interface and integration](docs/member2.md). Avatar entry, child home, Talk, Quiet, Break and the shared flow from classroom sessions to graded results and both reports. |
| **3 · Niu Yicheng** | [Identity and access](README-Member3.md). Teacher authentication, session lifecycle, learner profiles, preferences and permission checks. |
| **4 · DIWEICHEN** | [Progress and reporting](docs/member4-readme.md). Count the dots, offline practice saving, dashboard, learner reports, CSV and print exports. |

The member notes describe the individual modules. Follow [Run locally](#run-locally) for the integrated build.
