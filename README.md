![Learning Garden · PPDK USM · Group 3](docs/screenshots/learning-garden.png)

<p align="center"><strong>Seven activities, three levels and a picture board for asking for help</strong></p>

<p align="center">
  <a href="https://ppdk-learning-garden-g3.vercel.app/login"><img src="docs/screenshots/go-classroom.svg" alt="Open classroom"></a>
  <a href="#run-locally"><img src="docs/screenshots/go-local.svg" alt="Run locally"></a>
  <a href="docs/screenshots/README.md"><img src="docs/screenshots/go-gallery.svg" alt="Screenshots"></a>
</p>

**Learning Garden** is the PPDK USM digital learning platform for shared tablets and smartboards. Children choose a picture to start, ask for help with a tap and practise at their own pace. Teachers can see what each learner tried and which skills to revisit.

**Signing in** · Use the teacher account provided privately for the hosted classroom. For a self-guided tour, [run locally](#run-locally) with the [fictional teacher account](docs/testing/README.md#local-demo-account).

## Try a lesson

| Ask for help | Earn a reward |
| :---: | :---: |
| ![Siti chooses Help on a board of six picture requests](docs/member2/tablet-talk.png) | ![Two stars and the Number Star badge for completing Count together](docs/screenshots/number-star.png) |
| Talk displays “Please help me.” even in Quiet mode. | Siti can retry a question and still finish the activity. |

1. **Choose Siti.** Sign in, then select **Open authorised classroom session** or **Enter avatar selection**. Choose the panda to open [Siti’s home](docs/member2/tablet.png).
2. **Ask for help.** Switch on **Quiet** and tap **Talk → Help**. Close the board and open **Play & learn → Start → Count together**.
3. **Pause mid-question.** Try one wrong answer, then correct it. Open **Break** and press **I'm ready**. The answer stays selected. Get the next two questions right on the first try.
4. **Check the result.** Open **My progress**. Then go to **Home → Teacher tools → Teacher sign in**, sign in again and open Siti’s report from **Teacher dashboard**.

**Why 67%?** Siti finished all three questions. Two were correct on her first try, so she earned two stars. The first completion unlocks **Number Star**. Compare the latest attempt in [Siti’s progress](docs/screenshots/learner-progress.png) and the [teacher report](docs/member2/teacher-report.png).

## Architecture

![Vue classroom, Django services and the database transaction that links rewards to progress](docs/architecture/classroom.svg)

Vue keeps the lesson responsive. Django checks who is using the device and grades the answer history. A single database transaction saves the attempt, its reward and its progress record. If a connection drops, the browser can retry with the same attempt ID without awarding extra stars.

[Explore the 4+1 views](docs/architecture/README.md) · [API contract](docs/api.md) · [Vercel and PostgreSQL](docs/deployment.md)

## Quality evidence

**60 automated tests passed** · 50 Django tests and 10 queue and CSV tests. [Reproduce the checks](docs/testing/README.md)

| Design decision | What to check |
| --- | --- |
| **Accessibility** · [Picture requests](frontend/child/Support.vue) | Help stays visible without speech. Escape returns focus to Talk. Aiman uses the [high-contrast board](docs/member2/aac.png). |
| **Usability** · [Activity clock](frontend/child/useActivityClock.ts) | The [break timer](docs/member2/break.png) pauses active time and keeps the answer. Reaching zero never forces a return. |
| **Security** · [Role checks](backend/services/loginService/authorization.py) | The teacher can read the dashboard. Signed-out requests receive 401 and learner requests receive 403. |
| **Modifiability** · [Catalogue test](backend/tests/test_learning.py) | Adding First letters at three levels takes the catalogue from 18 to 21 exercise sets. The original 18 stay unchanged. |
| **Reliability** · [Offline queue](frontend/activityPages/client.ts) and [grading service](backend/services/activityService/activities.py) | Finish a loaded exercise offline. Reconnect and replay the same submission. Both reports show one result. |
| **Performance** · [Browser measurements](docs/member2/quality.json) | Across ten local interactions, the next animation-frame callback took at most 11.2 ms and scheduling audio took at most 2.5 ms. |

Sign-in and new lessons require a connection. Keep the tab open until pending results sync. The timings cover browser events. Physical display and speaker delay, along with usability in a classroom, still need evaluation.

## Run locally

**Windows submission ZIP** · Extract the whole archive and double-click [START-CLASSROOM.cmd](START-CLASSROOM.cmd). The ZIP includes the built interface. Install Python 3.12 first. The first launch may need internet access for dependencies.

**Git checkout** · With Python 3.12 and Node.js 24 installed, run these commands from the repository root in PowerShell.

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
python scripts/run_classroom.py --bootstrap
```

Open the address printed in the terminal, normally `http://127.0.0.1:8050/login`. Use the [fictional local teacher account](docs/testing/README.md#local-demo-account). Press `Ctrl+C` to stop the server. Local progress stays in SQLite.

## Group 3

**CKS221 / CSE341 · Software Architecture and Design · Assignment 2**

| Member | Contribution to the prototype |
| --- | --- |
| **1 · Sang Jianing** | [Learning and rewards](README-Member1.md). Exercise catalogue, difficulty levels, first-try grading, stars and badges. |
| **2 · Rakesh Reddy Bakkireddy** | [Child interface and integration](docs/member2.md). Avatar entry, child home, Talk, Quiet, Break and the shared flow from classroom sessions to graded results and both reports. |
| **3 · Niu Yicheng** | [Identity and access](README-Member3.md). Teacher authentication, session lifecycle, learner profiles, preferences and permission checks. |
| **4 · DIWEICHEN** | [Progress and reporting](docs/member4-readme.md). Count the dots, offline practice saving, dashboard, learner reports, CSV and print exports. |

The member notes describe the individual modules. Follow [Run locally](#run-locally) for the integrated build.
