# User Login Module — REST API contract

Base URL (direct backend): `http://127.0.0.1:8000/api`
Frontend development base URL: `http://127.0.0.1:5173/api` (Vite proxies `/api` to the Django server)

This contract covers only the User Login Module (Member 3): teacher authentication, classroom sessions, avatar entry, learner profiles and saved preferences. It does not define Learning Activity, reward, progress or teacher-dashboard APIs.

All request and response bodies are JSON (`Content-Type: application/json`). Paths in this module do **not** use a trailing slash. The frontend is same-origin through the Vite proxy; no CORS headers are configured, so other frontend packages should call `/api/...` from the same app or use the same proxy.

## 1. Authentication and roles

| Role | How the role is established | Scope |
| --- | --- | --- |
| `teacher` | `POST /api/auth/teacher-login` returns a teacher access/refresh pair | Own learner profiles and preferences; classroom session management |
| `child` | Teacher selects an avatar via `POST /api/auth/learner-session` inside an active classroom session | Own learner profile/preferences only, while that classroom session stays active |
| unauthenticated | No/invalid/expired/forged/revoked token | Only the two public endpoints (login, refresh) |

Send the token on every protected request:

```http
Authorization: Bearer <access-token>
```

The role is validated against the allowed roles, and the teacher, learner and classroom session are **re-checked against the database** on each request; request bodies and the frontend store are never trusted for authorization. The avatar key is display metadata, not a credential.

- Access TTL: 900 seconds (`JWT_ACCESS_TTL_SECONDS`), refresh TTL: 28 800 seconds (`JWT_REFRESH_TTL_SECONDS`).
- Access and refresh tokens are signed with HS256. Tokens are opaque to clients; read the server-verified context from `GET /api/auth/current-session` rather than decoding claims.
- The refresh token is teacher-only. A child token has no refresh token.
- `POST /api/auth/logout` increments the teacher's token version and closes any active classroom session, invalidating all previously issued teacher and child tokens.
- Opening a new classroom session closes the previous active one; child tokens from the old session return 401.
- Refresh returns a new access/refresh pair. A rotated-out refresh token is not stored in a used-token denylist, so it remains valid until its own expiry or until logout increments the token version.

### Startup sequence for other frontend modules

1. Teacher signs in: `POST /api/auth/teacher-login`.
2. Teacher opens a classroom session: `POST /api/auth/open-classroom-session`.
3. Load avatars: `GET /api/learner` (teacher + active classroom session).
4. Teacher selects one: `POST /api/auth/learner-session` with `{ "learner_id": <id> }`.
5. The response contains a child-only access token. The Login store keeps only that token for the selected learner, so a child using the shared tablet cannot switch to teacher mode or another learner without another teacher sign-in.
6. Any module can read the current learner/role with `GET /api/auth/current-session` or the exported `useLoginSession()` composable, but must still rely on the backend for enforcement.

## 2. Status codes and error shape

| Status | Meaning in this module |
| --- | --- |
| `200 OK` | Successful login/read/create/update/close/logout. Creation also returns 200 (not 201), per the A1 status convention. |
| `400 Bad Request` | Invalid input: missing/malformed/out-of-range fields, blank profile fields, duplicate avatar for the teacher, empty preference update. |
| `401 Unauthorized` | No credentials, invalid/expired/forged/revoked token, closed or replaced classroom session for a child token, or bad teacher credentials. Responses include `WWW-Authenticate: Bearer`. |
| `403 Forbidden` | Authenticated but not allowed: wrong role, teacher without an open classroom session where one is required, learner not assigned to this teacher (or nonexistent learner), child attempting teacher-only actions or another learner. |
| `405 Method Not Allowed` | Unsupported HTTP method on a known route. |

Errors use one JSON envelope on the User Login API:

```json
{
  "error": {
    "code": "forbidden",
    "message": "You do not have access to this learner.",
    "details": { "field": ["optional field errors"] }
  }
}
```

`details` is present only when there is structured validation detail. The frontend displays `error.message` and, for login, keeps the form visible. The response interceptor clears local auth and redirects to `/login` on 401/403 from any API call except `/api/auth/teacher-login`.

Common codes:

| Code | Typical status | Where |
| --- | --- | --- |
| `invalid_input` | 400 | DRF input validation or blank/invalid service input |
| `invalid_credentials` | 401 | Wrong teacher username/password |
| `unauthorized` | 401 | Missing/invalid/expired/revoked access token, or closed/replaced child session; also child-token middleware failures |
| `token_expired`, `invalid_token`, `token_revoked` | 401 | Refresh-token validation |
| `account_inactive` | 403 | Disabled teacher account tries to log in |
| `classroom_session_required` | 403 | Teacher tries avatar listing/selection without an open classroom session |
| `forbidden` | 403 | Wrong role, unassigned/unknown learner, child trying teacher-only action |
| `avatar_in_use` | 400 | Duplicate avatar key for the same teacher |

## 3. Shared response objects

Teacher profile (no password/hash is ever returned):

```json
{
  "id": 1,
  "username": "teacher1",
  "first_name": "Cikgu",
  "last_name": "Aisyah",
  "email": "teacher1@ppdk.example"
}
```

Learner profile:

```json
{ "id": 1, "display_name": "Aiman", "avatar_key": "lion" }
```

Learner preferences:

```json
{
  "font_size": 20,
  "high_contrast": true,
  "speech_enabled": true,
  "speech_rate": 4
}
```

Field rules: `font_size` integer 12–32 (default 16), `high_contrast` boolean (default false), `speech_enabled` boolean (default true), `speech_rate` integer 1–10 (default 5). A new learner or a learner without a preference row gets those defaults. Preference range/type validation is in the controller; role/ownership decisions are in the service.

Classroom session:

```json
{
  "id": "b4c45c56-5f8d-4c0f-a6a7-6d1d6d9c9e11",
  "opened_at": "2026-12-26T23:45:00+08:00",
  "closed_at": null,
  "is_active": true
}
```

Only one active classroom session may exist per teacher (database partial unique constraint plus transactional service logic). `closed_at` is null while open.

Seed data: teacher `teacher1` / `Teach@12345` owns learners Aiman (id 1, `lion`), Siti (id 2, `panda`), and Mei Ling (id 3, `fox`).

## 4. Endpoint reference

### 4.1 Teacher login — public

`POST /api/auth/teacher-login`

Request:

```json
{ "username": "teacher1", "password": "Teach@12345" }
```

Success 200:

```json
{
  "access": "eyJ...",
  "refresh": "eyJ...",
  "token_type": "Bearer",
  "expires_in": 900,
  "role": "teacher",
  "teacher": {
    "id": 1,
    "username": "teacher1",
    "first_name": "Cikgu",
    "last_name": "Aisyah",
    "email": "teacher1@ppdk.example"
  }
}
```

Errors: 400 `invalid_input`; 401 `invalid_credentials`; 403 `account_inactive`. Login does **not** open a classroom session. A disabled teacher is rejected after password verification.

### 4.2 Refresh teacher tokens — public (refresh credential in body)

`POST /api/auth/token-refresh`

Request:

```json
{ "refresh": "eyJ..." }
```

Success 200:

```json
{
  "access": "eyJ...",
  "refresh": "eyJ...",
  "token_type": "Bearer",
  "expires_in": 900,
  "role": "teacher"
}
```

Errors: 400 `invalid_input`; 401 `invalid_token` / `token_expired` / `token_revoked`. Refresh tokens are teacher-only and are checked against the current teacher token version.

### 4.3 Logout — teacher only

`POST /api/auth/logout` with teacher access token; no request body.

Success 200:

```json
{ "detail": "Logged out successfully." }
```

Side effects: increments the teacher token version, rejecting all prior teacher and child tokens, and closes any active classroom session. The teacher must sign in again. Errors: 401, 403.

### 4.4 Open a classroom session — teacher only

`POST /api/auth/open-classroom-session` with teacher access token; no body.

Success 200:

```json
{
  "detail": "Classroom session opened.",
  "classroom_session": {
    "id": "b4c45c56-5f8d-4c0f-a6a7-6d1d6d9c9e11",
    "opened_at": "2026-12-26T23:45:00+08:00",
    "closed_at": null,
    "is_active": true
  }
}
```

Any previous active session for that teacher is closed first. Other sessions' child tokens stop working with 401. Errors: 401, 403.

### 4.5 Close the classroom session — teacher only

`POST /api/auth/close-classroom-session` with teacher access token; no body.

Success 200 when a session was active:

```json
{
  "detail": "Classroom session closed.",
  "classroom_session": { "id": "...", "opened_at": "...", "closed_at": "2026-12-26T23:55:00+08:00", "is_active": false }
}
```

If no session is active, the call is idempotent and returns 200 with `"detail": "No active classroom session."` and `"classroom_session": null`. Child tokens for the closed session immediately become invalid (401). Errors: 401, 403.

### 4.6 Current session — teacher or child access token

`GET /api/auth/current-session`

Teacher with no open session (200):

```json
{
  "authenticated": true,
  "role": "teacher",
  "teacher": { "id": 1, "username": "teacher1", "first_name": "Cikgu", "last_name": "Aisyah", "email": "teacher1@ppdk.example" },
  "classroom_session": null,
  "active_learner": null,
  "preferences": null
}
```

Teacher with a session: `classroom_session` is the active session object; `active_learner` and `preferences` remain null.

Child with a live session (200):

```json
{
  "authenticated": true,
  "role": "child",
  "teacher": { "id": 1, "username": "teacher1", "first_name": "Cikgu", "last_name": "Aisyah", "email": "teacher1@ppdk.example" },
  "classroom_session": { "id": "...", "opened_at": "...", "closed_at": null, "is_active": true },
  "active_learner": { "id": 1, "display_name": "Aiman", "avatar_key": "lion" },
  "preferences": { "font_size": 20, "high_contrast": true, "speech_enabled": true, "speech_rate": 4 }
}
```

A missing/expired/forged token, or a child token whose classroom session was closed or replaced, returns 401. This is the endpoint the router guard uses to verify the session after a page refresh.

### 4.7 Select learner avatar — teacher + active classroom session

`POST /api/auth/learner-session`

Request:

```json
{ "learner_id": 1 }
```

Success 200:

```json
{
  "access": "eyJ...",
  "token_type": "Bearer",
  "expires_in": 900,
  "role": "child",
  "classroom_session": { "id": "...", "opened_at": "...", "closed_at": null, "is_active": true },
  "learner": { "id": 1, "display_name": "Aiman", "avatar_key": "lion" },
  "preferences": { "font_size": 20, "high_contrast": true, "speech_enabled": true, "speech_rate": 4 }
}
```

This is the avatar-selection API. It returns only a child access token (no refresh token), bound to the teacher, learner id and exact classroom session id. It rejects:

- 400 `invalid_input` for a missing/non-positive learner id;
- 401 for an invalid teacher token;
- 403 `classroom_session_required` with a valid teacher token but no open session;
- 403 `forbidden` for a child token, or a learner not assigned to that teacher (including unknown learner ids).

### 4.8 List learners for avatar selection — teacher + active classroom session

`GET /api/learner`

Success 200:

```json
{
  "classroom_session": { "id": "...", "opened_at": "...", "closed_at": null, "is_active": true },
  "learners": [
    { "id": 1, "display_name": "Aiman", "avatar_key": "lion" },
    { "id": 3, "display_name": "Mei Ling", "avatar_key": "fox" },
    { "id": 2, "display_name": "Siti", "avatar_key": "panda" }
  ]
}
```

Only learners owned by the signed-in teacher are returned, ordered by `display_name`, then id. Errors: 401; 403 `classroom_session_required` when no classroom session is open, or `forbidden` for a child token.

### 4.9 Create learner profile — teacher only

`POST /api/learner` with teacher access token. No classroom session is required for profile management.

Request:

```json
{ "display_name": "Aina", "avatar_key": "owl" }
```

Success 200: the created learner object. A default preference row is created in the same transaction. Validation: both fields are required, non-blank, max 120 chars (`display_name`) / 64 chars (`avatar_key`). `avatar_key` must be unique within the teacher's learners. Errors: 400 `invalid_input` or `avatar_in_use`; 401; 403.

### 4.10 Update learner profile — teacher only

`PATCH /api/learner/{learner_id}` with teacher access token. No classroom session is required.

Request: at least one of:

```json
{ "display_name": "Aina", "avatar_key": "owl" }
```

Success 200: updated learner object. Errors: 400 if the body is empty, blank fields, or the avatar is already used by another of the teacher's learners; 403 if the learner does not exist or does not belong to this teacher; 401.

### 4.11 Read saved preferences

`GET /api/learner/{learner_id}/preferences`

- A teacher may read a learner assigned to them (classroom session not required).
- A child may read only its own learner, and authentication already requires the issuing classroom session to be active.

Success 200:

```json
{
  "learner": { "id": 1, "display_name": "Aiman", "avatar_key": "lion" },
  "preferences": { "font_size": 20, "high_contrast": true, "speech_enabled": true, "speech_rate": 4 }
}
```

Errors: 401; 403 `forbidden` for another learner, an unknown learner, or a child asking for another learner. A missing preference row is created with defaults before returning 200.

### 4.12 Update saved preferences — teacher only

`PUT /api/learner/{learner_id}/preferences`
`PATCH /api/learner/{learner_id}/preferences` (same behavior; convenience alias)

Teacher access token required. **Both methods accept a partial object**; omitted fields stay unchanged (PUT is intentionally partial in this prototype for easy UI integration). At least one field is required.

Request:

```json
{ "font_size": 22, "high_contrast": true }
```

Success 200:

```json
{
  "detail": "Learner preferences updated.",
  "learner": { "id": 2, "display_name": "Siti", "avatar_key": "panda" },
  "preferences": { "font_size": 22, "high_contrast": true, "speech_enabled": true, "speech_rate": 5 }
}
```

Errors: 400 `invalid_input` for an empty body, wrong types, `font_size` outside 12–32 or `speech_rate` outside 1–10; 403 for a child token, or a learner not assigned to this teacher; 401. The child access path to preferences is read-only.

## 5. Authorization matrix

| Endpoint | Public | Teacher (no open session) | Teacher (open session) | Child (live session) |
| --- | --- | --- | --- | --- |
| `POST /api/auth/teacher-login` | Yes | — | — | — |
| `POST /api/auth/token-refresh` | Refresh token in body | — | — | — |
| `POST /api/auth/logout` | No | Yes | Yes | 403 |
| `POST /api/auth/open-classroom-session` | No | Yes | Yes | 403 |
| `POST /api/auth/close-classroom-session` | No | Yes | Yes | 403 |
| `GET /api/auth/current-session` | No | Yes (200, session null) | Yes | Yes (own learner) |
| `POST /api/auth/learner-session` | No | 403 `classroom_session_required` | Yes, own learner | 403 |
| `GET /api/learner` | No | 403 `classroom_session_required` | Yes, own learners | 403 |
| `POST /api/learner` | No | Yes | Yes | 403 |
| `PATCH /api/learner/{id}` | No | Yes, own learner | Yes, own learner | 403 |
| `GET /api/learner/{id}/preferences` | No | Yes, own learner | Yes, own learner | Yes, own learner only |
| `PUT/PATCH /api/learner/{id}/preferences` | No | Yes, own learner | Yes, own learner | 403 |

"Own learner" means `Learner.teacher_id == authenticated teacher_id` for a teacher, or the bound `learner_id` in a child token. Unknown and unassigned learner ids are deliberately indistinguishable (both 403 `forbidden`).

## 6. Endpoint additions relative to the Assignment 2 list

The required list from Assignment 2 is present. The following endpoints were added inside the same User Login Module to satisfy other stated requirements and the A1 Member 3 deliverables:

| Endpoint | Reason |
| --- | --- |
| `POST /api/auth/token-refresh` | Required JWT refresh behavior (Assignment 2 backend item 3) |
| `POST /api/auth/close-classroom-session` | Required "destroy classroom session" / session lifecycle |
| `POST /api/auth/learner-session` | The avatar-selection action. It issues the child-scoped token only after a teacher-authorized classroom session; needed to represent "select avatar" server-side and to test a child's access rights |
| `POST /api/learner` | A1 Member 3 deliverable: learner profile create API |
| `PATCH /api/learner/{id}` | A1 Member 3 deliverable: learner profile update API |
| `PATCH /api/learner/{id}/preferences` | Convenience alias of the required PUT (identical partial-update behavior) |

No other domain endpoint was added. In particular there is no delete learner endpoint, no report API, and no Learning Activity, reward, progress or teacher-dashboard endpoint.

One database table is beyond the three named entities (`user`, `learner`, `learner_preference`): `classroom_session`. It is required by the A1 rule that avatar entry is permitted only inside a teacher-authorized classroom session. Roles are token/permission concepts (`teacher`, `child`) and not stored in a separate table.

## 7. Integration notes for other frontend members

- The User Login module's axios client is `frontend/loginPages/api/http.ts` (`baseURL: "/api"`, JWT request interceptor, 401/403 clear-and-redirect). The public barrel currently exports the store/composable/types, not this internal client. Other packages should either keep their own API calls on the same `/api` origin and mirror the 401/403 behaviour, or coordinate with the module owner before importing internal files.
- After a page refresh, use `GET /api/auth/current-session` (or the store's `verifySession()`) before rendering a protected page. A teacher can be signed in with no classroom session; a child is valid only while the classroom session that issued the token is active.
- Read the current identity from `useLoginSession()` / `getCurrentRole()` / `getActiveLearnerId()` in `frontend/loginPages`. These are display/state helpers only and must not be used as authorization.
- Do not cache learner names or preferences in localStorage; only the auth bundle (`accessToken`, optional `refreshToken`, `role`) is kept in sessionStorage under `ppdk.login.auth.v1`. The backend rechecks ownership on every request.
- The Login store's teacher refresh action exists (`refreshTeacherAccess()`), but the axios interceptor intentionally does not auto-refresh on 401: the required UX is to clear local auth and return to the login view. A background refresh can be added by another module later, but must still handle 401/403 by clearing state.
- An authorised teacher can open a new classroom session at any time; that invalidates the old session. Coordinate with the User Login store rather than keeping a stale session id.
- All endpoints return the standard error envelope, including 401/403; display `error.message` to the user and avoid showing raw tokens.

## 8. PowerShell quick smoke

Start the backend on `127.0.0.1:8000` and run from PowerShell:

```powershell
$base = 'http://127.0.0.1:8000/api'
$loginBody = @{ username = 'teacher1'; password = 'Teach@12345' } | ConvertTo-Json
$login = Invoke-RestMethod -Method Post -Uri "$base/auth/teacher-login" -ContentType 'application/json' -Body $loginBody
$teacherHeaders = @{ Authorization = "Bearer $($login.access)" }

$session = Invoke-RestMethod -Method Post -Uri "$base/auth/open-classroom-session" -Headers $teacherHeaders
$learners = Invoke-RestMethod -Uri "$base/learner" -Headers $teacherHeaders
$learners.learners | Format-Table id, display_name, avatar_key

$child = Invoke-RestMethod -Method Post -Uri "$base/auth/learner-session" -Headers $teacherHeaders -ContentType 'application/json' -Body (@{ learner_id = 1 } | ConvertTo-Json)
$childHeaders = @{ Authorization = "Bearer $($child.access)" }
Invoke-RestMethod -Uri "$base/learner/1/preferences" -Headers $childHeaders | ConvertTo-Json -Depth 5
```

For screenshot evidence, including the 401 no-login, 403 classroom-session/cross-learner and expired-token cases, the browser flows and copy-paste DevTools snippets are in `docs/security-test-evidence.md`.
