# PPDK Learning Garden · Group 3

**Integrated prototype · Member 2 branch**
Start with the [setup, demonstration and test guide](docs/member2.md).
This branch combines [learning and rewards](README-Member1.md), child navigation and communication, teacher and learner sessions, and [progress and reports](docs/member4-readme.md). Use a fresh demo database with both fixtures. The individual module notes below describe earlier snapshots.

---


# PPDK Digital Learning Platform — User Login Module

**CSE341 Assignment 2 · Member 3 individual submission**

This is the Member 3 contribution snapshot. It covers: **teacher authentication, authorized classroom sessions, child avatar entry, learner profiles and saved preferences, and backend RBAC**. Other group modules are not included in this submission.

This module deliberately does **not** implement Learning Activity, AAC board, Reward, Progress Tracking, Teacher Dashboard reporting, offline sync, or accessibility styling. Those are other members' modules. The APIs in `docs/api.md` are the contract for them.

## 1. What exists

| Area | Implemented |
| --- | --- |
| Teacher sign-in | `POST /api/auth/teacher-login`, refresh, logout, JWT Bearer authentication, hashed passwords |
| Classroom session | Teacher opens/closes an authorized classroom session; avatar selection requires it; logout revokes tokens and closes it |
| Learner entry | Teacher lists own learners inside an active session; selecting an avatar issues a child-scoped token bound to that session |
| Learner data | Profile list/create/update APIs and preference read/update APIs |
| Authorization | Reusable teacher/child permission classes, `roles_required` decorator, service-level checks, scoped learner access |
| Vue frontend | Functional teacher login form, avatar-selection/profile page, Pinia store, axios interceptors, router guard, composables |
| Seed + tests | One teacher, three learners with preferences, 18 backend tests covering A1 Table 7.2 plus lifecycle/role/forgery checks |

## 2. Package mapping (Assignment 1, Development View)

```
backend/
  config/                  Django project bootstrap (settings/urls/wsgi/asgi)
  routes_controller/       routes-controller: validation, serialization, HTTP status only
  services/loginService/   Service layer: authentication, authorization rules, learner use cases
  middleware/              JWT authentication, role/session permissions, roles_required decorator, JSON error handler
  repository/              Only layer that performs ORM queries
  models/                  Teacher (user table), Learner, LearnerPreference, ClassroomSession, Role enum
  tests/                   Backend API/security tests
  manage.py

database/
  schema/                  Django migration 0001_initial (MIGRATION_MODULES)
  seed/demo_data.json      Fixture: teacher, learners, preferences

frontend/
  loginPages/              Teacher login + avatar/profile pages, API client, Pinia store, composables
  router/                  Vue Router with teacher/child route protection
  main.ts, App.vue, ...    Vite/Vue bootstrap only

docs/
  a1-context.md            Assignment 1 architecture context supplied for this task
  api.md                   REST API contract for the other members
  security-test-evidence.md Manual screenshot/test instructions for A1 Table 7.2
```

A1 writes the controller package as `routes-controller`; Python cannot import a hyphenated package name, so this module uses the Python-safe `backend/routes_controller`. It is the same package role. `loginService` and `loginPages` keep the A1 spelling.

### Dependency direction

```
frontend/router  -->  frontend/loginPages (views, stores, api)
frontend/loginPages  -->  REST /api only (axios; never imports a database driver)

backend/routes_controller  -->  backend/services/loginService
backend/routes_controller  -->  backend/middleware (permissions/authentication)
backend/services/loginService  -->  backend/repository  -->  backend/models
backend/middleware (permission checks)  -->  backend/services/loginService/authorization
backend/middleware (authentication)  -->  backend/services/loginService/auth_service
```

There are no cycles. `frontend/loginPages` does not import `frontend/router`; the axios interceptor uses a hard redirect after 401/403. The controller imports no model class, and only `backend/repository` queries the ORM (verified by grep and enforced by tests). The backend contains no transaction/logic in views beyond input validation and response formatting.

`backend/config/` and `backend/manage.py` are Django bootstrap, not new business modules. `classroom_session` is the only table beyond the A1 entity list; it persists the teacher-authorized session that the assignment requires before avatar entry.

## 3. Security model

- **Passwords** are created with `Teacher.set_password` / PBKDF2-SHA256. The seed fixture stores a hash, never plaintext. No API returns a password hash.
- **Teacher tokens**: HS256 JWT access (900 s default) + refresh (28 800 s default). Tokens carry role, teacher id, token version and a unique id. Refresh tokens are accepted only for teachers.
- **Logout** increments `user.token_version` and closes the teacher's active classroom session. Every teacher and child token issued before logout is rejected with 401.
- **Classroom session**: a teacher action (`open-classroom-session`) creates the server-side session. Opening a new one closes the old one. Avatar entry requires the signed teacher + an active session + a learner owned by that teacher. A child token is bound to the teacher, learner and session id; closing/replacing the session invalidates it.
- **Avatar is not a credential**: the avatar key is display metadata. No API accepts an avatar key as proof of identity.
- **Child role**: can read its own learner's preferences (inside the live classroom session) and its own current-session view. It cannot list learners, update preferences, or access another learner.
- **Teacher role**: can manage only learners whose `teacher` FK is the authenticated teacher. Missing/unassigned learner ids return 403 rather than revealing whether an id exists.
- **401 vs 403**: missing/expired/forged/revoked tokens and child tokens for closed sessions are 401. Authenticated-but-not-allowed actions (wrong role, no open session, wrong learner) are 403.
- **Frontend**: the request interceptor adds `Authorization: Bearer <token>`; the response interceptor clears local credentials and redirects on 401/403 (except teacher-login errors, which stay on the form for display). The router guard verifies `/api/auth/current-session` on protected navigation. These are UX conveniences; every backend endpoint repeats the checks.
- **Shared tablets**: only the active access token, optional teacher refresh token and a role hint are stored in `sessionStorage` under `ppdk.login.auth.v1`. After avatar selection only the child access token remains, so a child cannot switch to teacher mode or another learner without a fresh teacher sign-in. No learner name/preferences are cached in web storage.
- **Production defaults to change**: set `DJANGO_SECRET_KEY`, `JWT_SIGNING_KEY`, `DJANGO_DEBUG=0`, and serve over HTTPS. The default key and `DEBUG=1` are local development conveniences.

Status convention: `200` success, `400` invalid input, `401` unauthenticated, `403` authenticated but forbidden. All errors are JSON: `{"error": {"code": "...", "message": "...", "details": ...}}`. 401 responses include `WWW-Authenticate: Bearer`.

## 4. Seed data

| Teacher | Password | Owned learners |
| --- | --- | --- |
| `teacher1` | `Teach@12345` | Aiman (lion), Siti (panda), Mei Ling (fox) |

Aiman: font size 20, high contrast on, speech on, rate 4. Siti: 16/false/true/5. Mei Ling: 24/true/false/3.

The fixture is `database/seed/demo_data.json` and contains seven objects (one teacher, three learners, three preference rows).

## 5. Run the prototype

Prerequisites used/tested: Python 3.12 (Django 6.1.4, DRF 3.18.3, PyJWT 2.15.1), Node.js 24 and pnpm 11.28.5. Node 20+ should work for the Vite 6 frontend.

### Backend (terminal 1, from the repository root)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python backend\manage.py migrate
python backend\manage.py loaddata demo_data
python backend\manage.py runserver 127.0.0.1:8000
```

If the database file already exists and you want a clean demo state:

```powershell
python backend\manage.py flush --noinput
python backend\manage.py loaddata demo_data
```

Optional environment variables: `DJANGO_DB_PATH`, `DJANGO_SECRET_KEY`, `JWT_SIGNING_KEY`, `JWT_ACCESS_TTL_SECONDS` (default 900), `JWT_REFRESH_TTL_SECONDS` (default 28800), `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`.

### Frontend (terminal 2)

```powershell
cd frontend
pnpm install
pnpm dev
```

Open <http://127.0.0.1:5173>. The Vite dev server proxies `/api` to `http://127.0.0.1:8000`, so the browser never talks to the database or directly to another origin. Use `pnpm typecheck` and `pnpm build` for verification.

If pnpm is not installed: `npm install -g pnpm@11`.

### Tests / build verification

From the repository root, with the backend virtualenv active:

```powershell
python backend\manage.py check
python backend\manage.py test tests -v 2
```

Expected current result: `Ran 18 tests ... OK`. Test names map directly to Table 7.2 cases; see `docs/security-test-evidence.md`.

```powershell
cd frontend
pnpm typecheck
pnpm build
```

Both commands passed on the delivered source. A live smoke test also verified the HTTP flow: 401 without login, 403 avatar entry without a classroom session, 403 child access to Siti's preferences, 200 teacher login/session/list/update, 401 after logout/close/expired-or-invalid token.

## 6. Frontend exports for other members

`frontend/loginPages/index.ts` re-exports the store, types, and composables. The composable module is `frontend/loginPages/composables/useLoginSession.ts`:

```ts
import {
  useLoginSession,
  getActiveLearnerId,
  getCurrentRole,
} from "../loginPages";

const { activeLearnerId, role, preferences } = useLoginSession();
// getActiveLearnerId(): number | null
// getCurrentRole(): "teacher" | "child" | null
```

Other members should consume `GET /api/auth/current-session` or the stores' `activeLearnerId`/`role`; they must not treat these client values as authorization. The backend still verifies the JWT, role, classroom session and learner ownership on every request.

## 7. Deliberate scope boundaries

- No Learning Activity, AAC, reward, progress or dashboard pages/business logic were created.
- No report APIs; the only persisted learner data in this module is the profile and saved preferences.
- The avatar page displays the selected learner's saved preferences; a teacher preference-editing screen is intentionally left to Member 4 (Teacher Dashboard). Backend update APIs exist and are tested.
- The frontend keeps the teacher refresh token and provides a `refreshTeacherAccess()` store action, but the axios interceptor does not auto-refresh on 401: the assignment requires 401 handling to clear the token and return to login. Access lifetime is 15 minutes by default.
- No table/model was added beyond `user`, `learner`, `learner_preference`, and the assignment-required `classroom_session`.
- A1 says the frontend may use backend routes-controller only and never the database; this module's frontend has no database dependency and all calls are `/api/...` REST calls.

## 8. Documentation index

- [REST API contract](docs/api.md)
- [Manual security test evidence for A1 Table 7.2](docs/security-test-evidence.md)
- [Assignment 1 architecture context](docs/a1-context.md)
- Backend tests: [backend/tests/test_auth_api.py](backend/tests/test_auth_api.py)
