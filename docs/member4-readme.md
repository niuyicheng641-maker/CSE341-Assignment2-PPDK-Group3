# Member 4 — Progress, Teacher Dashboard, Reports and Offline Reliability

This is a **combined development snapshot based on Member 3's supplied ZIP**, not the final four-member project. No external repository was modified. The Member 4 demo is an integration harness, not a replacement for Member 1's activities or Member 2's home screen.

## Implemented
- Progress Service: persist immutable completed attempts; UUID idempotency, score/duration validation, child identity and learner ownership validation.
- Dashboard Service / Report: teacher-only summary even without an open classroom session; aggregate by learner/category; chronological records, pagination, learner preferences, CSV export (all available rows), print/PDF via browser.
- Offline reliability: IndexedDB write before every send; scope by teacher and learner; retry on network/server failure; reconnect sync; keep results on unauthorized/expired token; quarantine invalid/conflicting records. Optional production Service Worker caches built assets only.
- Real auth from Member 3; no new auth/database stack.
- Reward adapters: **not a second reward system**. Member 1 connects existing allocation and reporting functions; reward display explicitly unavailable until connected.
- Shared styles for teacher sign-in, avatar selection, learner pages and reports. Main controls have 48 px minimum targets, with keyboard focus indicators. The learner's saved font size and high contrast apply after avatar selection, with a 16 px minimum base size.
- **Count the dots** is a local mathematics practice with three questions. It saves the score from the selected answers, elapsed time and completion timestamp through the existing offline queue. It appears in both learner progress and the teacher report. This exercise is outside the Member 1 rewards catalogue.
- Sample completion screen to test reliability before activity pages arrive. The fixed 80%/120-second result is synthetic and labelled demo; no automatically seeded progress or reward.

## Run locally (Windows, PowerShell)
Use Python 3.12, Node.js 24, pnpm (same lockfile as Member 3). SQLite is the actual database configuration. Do not switch database independently.

Extract the project and open its root (contains backend, frontend, database and requirements.txt). Terminal 1:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python backend\manage.py migrate
    python backend\manage.py loaddata demo_data
    python backend\manage.py runserver 127.0.0.1:8000

Use fixture only on a fresh demo database; re-loading can alter existing fixture records. No real child data is needed. Terminal 2:

    cd frontend
    pnpm install --frozen-lockfile
    pnpm dev

Open http://127.0.0.1:5173. Demo teacher: teacher1 / Teach@12345. These are local demo credentials only. Use localhost/HTTPS (needed by crypto UUID and Service Worker).

## Demo workflow
1. Teacher sign-in → Teacher dashboard. With fresh DB, learner count is 3, other metrics show zero/no score.
2. Return to Teacher account → Open authorised classroom session → Select Aiman.
3. Choose Count the dots to try a scored activity. For the fixed offline test fixture, expand Display preferences and testing and open Offline progress demo. Use DevTools Network → Offline without refreshing. Click Save sample result. Expect one pending result, local durable queue, no server record yet.
4. Restore network → automatic sync. Expect zero pending and last-synchronized timestamp. For transient failures, Retry sync or periodic retry.
5. Open My progress and see the record. Back → Teacher sign in → sign in → Teacher dashboard → Aiman → View. Actual database summary and latest record are displayed.
6. Edit preferences and save; CSV exports available records; Print / PDF uses browser print with current page's records. Choose Save as PDF.
7. For token expiry, queue while offline, then let the 15-minute child token expire or close the classroom session using a separate authenticated teacher browser. On reconnect the result remains pending and the browser requests teacher login. Select the same learner again; queue resumes. Selecting another learner cannot submit or show the former learner's queued records.

## Test commands
From repo root:

    python backend\manage.py check
    python backend\manage.py makemigrations --check --dry-run
    python backend\manage.py test tests -v 2
    cd frontend
    pnpm typecheck
    pnpm build
    pnpm test:member4

Optional browser integration test (fresh demo DB, running backend + frontend; Playwright + browser are test-only dependencies):

    python -m pip install playwright
    python -m playwright install chromium
    python scripts\test_member4_browser.py

Run the browser test at the repository root with a fresh demo database. The test saves two synthetic samples, completes one scored counting practice and updates learner preferences. Set `CHROMIUM_PATH` to use an existing Chromium-based browser.

For production-build checks, run `pnpm build` and `pnpm preview --host 127.0.0.1` in `frontend` while the demo backend is running. Set `BASE_URL=http://127.0.0.1:4173` and `CHECK_PRODUCTION_CACHE=1` before running the browser test. Set `CHECK_SCREENSHOTS` to an existing directory to save screenshots and an A4 sample report PDF. On Node 22.12, run the queue suite with `node --experimental-strip-types --test tests/queue.test.ts`.

## Package and merge
New backend files follow existing routes_controller → services → repository → models dependency direction. Shared files have necessary registration/navigation changes. New migration database/schema/0002_member4_progress.py depends on 0001_initial. If Member 1 also creates a migration from 0001, inspect both and create a Django merge migration (python backend/manage.py makemigrations --merge) after both models are registered. Do not overwrite their migration or delete database.

Create a member4 branch from the exact Member 3 branch used as baseline. Copy new/changed files into checkout, or use the supplied patch: git apply --check then git apply. Review diff and commit. If Member 2 or Member 1 modified shared files, manually merge those small changes. Do NOT commit node_modules, dist, db.sqlite3, .venv, or tokens. No changes pushed to GitHub.

## Known boundaries
- Member 1 and Member 2 source is needed for their activity catalogue, reward logic, shared learner home and final four-member integration. The local counting practice covers the progress integration path while those modules are pending.
- Speech enablement and rate are saved and exposed to learner modules. Applying those values during activity narration remains part of their integration.
- Finishing an already-loaded activity offline is supported. No offline sign-in, offline loading of unvisited activities, offline teacher reports, or guarantee after full reload while disconnected. In-memory identity queues for previously authorized learner; server checks every replay.
- A pending entry stores numeric IDs, category, score, duration, activity ID and timestamp; no name, preferences, password or JWT. IndexedDB is origin/device-local, not encrypted. Use synthetic data for demo. In real deployment, define retention, device protection and authorized cleanup of abandoned pending/blocked results.
- Score/category validated for format/range; verification against actual catalogue/scoring requires Member 1. Not tamper-proof assessment. Backend derives authority from token and checks requested learner.
- Member 1 reward handler must enforce idempotency by completion ID; Member 4 cannot verify unseen reward implementation. Demo activity ID never triggers rewards.
- Print/PDF includes currently displayed record page; CSV exports available records. Concurrent mutations can require CSV retry.
- Keep SQLite for the prototype unless group explicitly migrates together. Real deployment requires secrets, HTTPS, and privacy measures (Member 3 README).
