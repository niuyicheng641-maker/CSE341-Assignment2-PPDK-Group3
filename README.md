# PPDK Learning Garden

**CSE341 Assignment 2 · Group 3 · Member 2 — Rakesh**

This branch connects teacher sign-in, learning activities and progress reports. A learner can choose a picture, ask for help, take a break and return to the same question.

| Child home | Talk board |
| --- | --- |
| ![Siti’s home with four picture choices and a shared toolbar](docs/member2/tablet.png) | ![Six picture requests on the Talk board](docs/member2/tablet-talk.png) |

## My contribution

- **Child interface.** I redesigned sign-in and avatar selection, built the [child home](frontend/child/Home.vue) and added a simplified progress view. The screens use the learner’s saved display preferences.
- **Communication and breaks.** I built the [Talk board and shared controls](frontend/child/Support.vue). Six picture requests work with optional speech. Quiet keeps messages visible. Break starts a 60-second timer, pauses activity timing and preserves the answer until the learner returns.
- **Integration.** I combined the routes and database migrations. Each new Garden result [saves its score and active time](backend/repository/learning.py) with the same attempt ID as the reward. Retrying an upload does not duplicate the result.

## Run the demo

Use Python 3.12 and Node.js 24. From a fresh checkout, run these commands in Windows PowerShell. Load the two fixtures once on a new database.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py loaddata demo_data activities
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe backend/manage.py runserver 127.0.0.1:8046 --settings=config.demo --noreload
```

1. Open [the local demo](http://127.0.0.1:8046/login) and use the [fictional teacher account](docs/member2.md#run-locally).
2. Choose **Open authorised classroom session** or **Enter avatar selection** if the classroom is already open. Select **Siti** for the standard theme or **Aiman** for high contrast.
3. Try **Talk → Help**, then **Play & learn → Count together**. Answer a question, select **Break**, then **I'm ready**. The selected answer stays in place.
4. Finish the activity and open **Home → My progress**. Return through **Home → Teacher tools → Teacher sign in** to check the same result in **Teacher dashboard**.

## Verification

All 41 backend tests and 9 queue and CSV tests passed. In one demo, two correct first tries out of three earned two stars. Both reports showed 67% for the same attempt.

[Browser tests and screenshots](docs/member2.md) · [Recorded measurements](docs/member2/quality.json) · [Integration test](backend/tests/test_learning.py)

**Prototype limits.** Sign-in needs a connection. Loaded activities can queue results offline. The teacher report shows scores and time. Its separate reward-points field is still disconnected.

## Team modules

[Member 1 · Activities and rewards](README-Member1.md) · [Member 2 · Child interface and integration](docs/member2.md) · [Member 3 · Authentication and learner profiles](README-Member3.md) · [Member 4 · Progress, reports and offline sync](docs/member4-readme.md)
