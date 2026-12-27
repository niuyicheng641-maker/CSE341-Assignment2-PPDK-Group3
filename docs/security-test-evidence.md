# Security test evidence — A1 Table 7.2

This document gives reproducible manual checks for the User Login Module
(Member 3) and maps them to the automated test suite. It is supplementary
evidence for the Assignment 1 security quality scenario:

> A child or an unauthorised teacher must not be able to access another
> learner's reports or settings. The teacher is authenticated, the classroom
> session is opened and authorised by that teacher, and every protected
> request is authorised on the backend.

In this module the protected per-learner **settings** are the saved
interaction preferences (`LearnerPreference`). Learner reports belong to
Member 4 and are not implemented here. The same backend authorisation helper
(`backend/services/loginService/authorization.py`) is reused by the
learner-profile and preference endpoints, so the checks below exercise the
shared rule.

The avatar is not a credential. Selecting an avatar is accepted only after a
teacher has signed in and opened a classroom session, and the resulting child
token is bound to that teacher, that learner and that exact classroom session.

## Test matrix

| A1 case | Action | Expected result | Covered by |
|---|---|---|---|
| 1 | Call a protected API without signing in | `401 Unauthorized`, JSON error, `WWW-Authenticate: Bearer` | Manual Case 1; `test_case_1_*` |
| 2 | Try to select/enter a learner without a classroom session | `403 Forbidden`, code `classroom_session_required` | Manual Case 2; `test_case_2_*` |
| 3 | Child tries to read another learner's preferences; another teacher tries to reach an unassigned learner | `403 Forbidden`, code `forbidden`; own profile is still readable | Manual Case 3; `test_case_3_*`, `test_teacher_cannot_access_another_teachers_learner` |
| 4 | Valid teacher signs in, opens a session, lists learners and updates a preference | `200 OK` at each step; JWT access and refresh tokens returned | Manual Case 4; `test_case_4_*` |
| 5 | Use an expired JWT access token | `401 Unauthorized`, code `unauthorized` | Manual Case 5; `test_case_5_*` |

The backend uses `401` when the caller is not authenticated (no token,
invalid/forged/expired token, or a child token whose classroom session has
ended), `403` when the caller is authenticated but lacks permission (for
example, a teacher with no open session, a child asking for another learner,
or a teacher asking for a learner assigned to another teacher), and `400` for
invalid input. All responses are JSON.

## 1. Prerequisites

Run the commands from the repository root in Windows PowerShell.

### Backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python backend\manage.py migrate
python backend\manage.py loaddata demo_data
python backend\manage.py runserver 127.0.0.1:8000 --noreload
```

The local workspace currently includes a migrated and seeded `db.sqlite3`.
Because database files are normally not committed, a fresh clone must run the
`migrate` and `loaddata` commands above once. If a local database needs to be
reset to exactly the fixture (this deletes local demo data), stop the backend
and run:

```powershell
python backend\manage.py flush --noinput
python backend\manage.py loaddata demo_data
```

### Frontend

In a second PowerShell window:

```powershell
cd frontend
pnpm install
pnpm dev
```

Open `http://127.0.0.1:5173/login` in an **incognito/private** browser window.
The Vite development server proxies `/api` to `http://127.0.0.1:8000`.

### Seed data

| Entity | Value |
|---|---|
| Teacher username | `teacher1` |
| Teacher password | `Teach@12345` (stored as a PBKDF2-SHA256 hash in the fixture) |
| Teacher name | Cikgu Aisyah |
| Learner 1 | Aiman, avatar `lion` |
| Learner 2 | Siti, avatar `panda` |
| Learner 3 | Mei Ling, avatar `fox` |

### DevTools helpers

Open DevTools (F12) and use the **Console** tab. Section 2 below uses raw
`fetch(...)` calls. Raw `fetch` is deliberate: it shows the backend response
without the SPA's axios interceptor automatically redirecting the page on a
401/403. These calls still go through the same backend authentication and
authorization middleware as the normal UI requests.

The SPA stores only its tokens and role in `sessionStorage` under the key
`ppdk.login.auth.v1`:

```js
JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1'))
// { accessToken: "...", refreshToken: "..." | null, role: "teacher" | "child" }
```

Useful one-liners:

```js
// Read the current JWT (for a request header)
JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1')).accessToken
```

```js
// Return to a clean, signed-out browser state
sessionStorage.clear(); location.assign('/login');
```

If Chrome blocks pasting into the console, type `allow pasting` and press
Enter first.

> Run the cases in order. Case 2 requires that no classroom session is open.
> The seed state has no classroom session. Selecting **Teacher sign in** on the
> child page clears the browser's child token but deliberately leaves the
> teacher's backend classroom session open, so Case 4 may start with an active
> session. The walkthrough handles both states.

---

## Case 1 — Protected API without login returns 401

**Goal:** show that a protected endpoint is refused when no login credential
is supplied.

1. Use a fresh incognito window and open `http://127.0.0.1:5173/login`.
2. Visit `http://127.0.0.1:5173/avatars` directly in the address bar.
   - The Vue router guard sends you to
     `/login?reason=authentication_required`.
   - The page shows: "Please sign in as a teacher to continue."
   - This is only the convenience guard; the real check is the next step.
3. In the DevTools Console, run:

```js
(async () => {
  for (const path of ['/api/auth/current-session', '/api/learner']) {
    const response = await fetch(path);
    console.log(path, response.status,
      response.headers.get('WWW-Authenticate'),
      await response.text());
  }
})();
```

**Expected**

- `GET /api/auth/current-session` → `401`
- `GET /api/learner` → `401`
- Header: `WWW-Authenticate: Bearer`
- Body (representative): 
  `{"error":{"code":"unauthorized","message":"Authentication credentials were not provided."}}`

**Screenshot points**

- The redirected URL/message on the login page.
- The Console output showing both `401` lines.

---

## Case 2 — Avatar selection without an opened classroom session is rejected

**Goal:** a valid teacher login alone is not enough. A teacher must open a
classroom session before a learner can be selected or listed for selection.

1. Ensure no classroom session is open. From the seed state it is closed; if
   you have already opened one, reset the demo database and restart the
   backend (see section 1).
2. On `/login`, sign in with `teacher1` / `Teach@12345`.
3. Confirm the page shows:
   - "Signed in as Cikgu Aisyah."
   - "No classroom session is open."
   - **Do not** click "Open authorised classroom session" yet.
4. Try `/avatars` in the address bar.
   - Expected: redirected to
     `/login?reason=classroom_session_required`.
   - Expected message: "Open an authorised classroom session before selecting
     a learner avatar."
5. Back on the login page, run this in the Console:

```js
(async () => {
  const stored = JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1'));
  console.log('role:', stored?.role);

  const headers = {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${stored.accessToken}`,
  };

  const select = await fetch('/api/auth/learner-session', {
    method: 'POST',
    headers,
    body: JSON.stringify({ learner_id: 1 }),
  });
  console.log('select learner:', select.status, await select.text());

  const list = await fetch('/api/learner', {
    headers: { Authorization: headers.Authorization },
  });
  console.log('list learners:', list.status, await list.text());
})();
```

**Expected**

- `role: teacher`
- `POST /api/auth/learner-session` → `403`
  - Code `classroom_session_required`
  - Message: "An active classroom session is required before selecting a
    learner."
- `GET /api/learner` → `403` with the same code/message.
- The avatar buttons are not shown on `/avatars`, and the backend refuses the
  direct requests even with a valid teacher JWT.

**Screenshot points**

- Login page with "No classroom session is open." and the signed-in teacher.
- Redirected `/avatars` attempt with the classroom-session message.
- Console output showing the `403` responses.

---

## Case 3 — Child cannot read another learner's preferences (403)

**Goal:** show that, once inside a classroom session as a child, the child can
read only their own saved preferences. Another learner's profile is forbidden
by the server, not merely hidden by the UI.

1. Starting from the signed-in teacher in Case 2, click
   **"Open authorised classroom session"**.
   - The app opens the session and navigates to `/avatars`.
   - The page now lists the teacher's learners: Aiman, Mei Ling and Siti.
2. Click **Aiman** (the avatar button or "Select Aiman").
   - The page changes to Aiman's child profile.
   - It shows Aiman and his preferences. It no longer shows the other
     learners.
3. In the Console, confirm the current role and token type:

```js
(() => {
  const stored = JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1'));
  console.log({
    role: stored.role,
    hasAccessToken: Boolean(stored.accessToken),
    hasRefreshToken: Boolean(stored.refreshToken),
  });
})();
```

Expected:

```text
{ role: "child", hasAccessToken: true, hasRefreshToken: false }
```

The teacher tokens were replaced by the child token in the browser. This is
intentional for shared tablets: a child in learner mode cannot switch back to
teacher mode without the teacher's password.

4. Run the cross-learner request from Aiman's session:

```js
(async () => {
  const stored = JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1'));
  const headers = { Authorization: `Bearer ${stored.accessToken}` };

  const other = await fetch('/api/learner/2/preferences', { headers });
  console.log('Siti (other learner):', other.status, await other.text());

  const own = await fetch('/api/learner/1/preferences', { headers });
  console.log('Aiman (own profile):', own.status, await own.text());
})();
```

**Expected**

- Aiman's child token asking for learner 2 (Siti) → `403`
  - Body: `{"error":{"code":"forbidden","message":"You do not have access to this learner."}}`
- Aiman's child token asking for learner 1 (his own profile) → `200`, with
  `preferences.font_size` equal to `20` in the seed data.
- Optional: requesting learner `999` also returns the same `403`, not a
  different "not found" response. This avoids revealing which learner IDs
  exist.

**Screenshot points**

- Aiman's child profile (name and preferences, no learner list).
- Console output with the `403` for Siti and the `200` for Aiman.

**Why this is backend enforcement:** the UI never offered another learner to
click once Aiman was selected. The direct request with the child's valid JWT
still fails at `require_learner_access` in the service layer because the
authenticated child's `learner_id` claim is 1, not 2.

---

## Case 4 — Valid teacher login, open session, list learners, update preference

**Goal:** demonstrate the complete authorised teacher flow and that the
issued JWT access token is a three-segment JWT.

This case can be run after Case 3:

1. On Aiman's child page, click **"Teacher sign in"**.
   - The local child token is cleared and you are returned to `/login`.
   - The backend classroom session remains open (by design).
2. Open the DevTools **Network** tab, check **Preserve log**, and clear the
   request list. This is optional visual proof of the JWT login response.
3. Sign in with `teacher1` / `Teach@12345`.
   - The login response is `200` and contains `access`, `refresh`,
     `token_type: "Bearer"`, `expires_in`, `role: "teacher"` and `teacher`.
   - The page shows "Signed in as Cikgu Aisyah." and either "Classroom session
     active." or "No classroom session is open." depending on whether the
     session from Case 3 is still open.
4. Run the following in the Console to verify the JWT stored by the SPA:

```js
(() => {
  const stored = JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1'));
  console.log({
    role: stored.role,
    jwtParts: stored.accessToken.split('.').length,
    hasRefreshToken: Boolean(stored.refreshToken),
  });
})();
```

**Expected:** `role: "teacher"`, `jwtParts: 3`, `hasRefreshToken: true`.

5. Click **"Open a new classroom session"** if a session is already active;
   otherwise click **"Open authorised classroom session"**.
   - Expected: `200`, the app opens/replaces the classroom session and
     navigates to `/avatars`.
   - The teacher sees the learner list (Aiman, Mei Ling, Siti).
6. List learners through the API from the Console:

```js
(async () => {
  const stored = JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1'));
  const response = await fetch('/api/learner', {
    headers: { Authorization: `Bearer ${stored.accessToken}` },
  });
  console.log('learners:', response.status, await response.text());
})();
```

**Expected:** `200`, a `learners` array containing Aiman (id 1), Mei Ling
(id 3) and Siti (id 2), plus the current `classroom_session`.

7. Update Aiman's saved preferences through the API (there is intentionally no
   preference-editing UI in this Member 3 module; the API is the interface for
   other members):

```js
(async () => {
  const stored = JSON.parse(sessionStorage.getItem('ppdk.login.auth.v1'));
  const response = await fetch('/api/learner/1/preferences', {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${stored.accessToken}`,
    },
    body: JSON.stringify({ font_size: 22, high_contrast: false }),
  });
  console.log('update:', response.status, await response.text());
})();
```

**Expected:** `200`, with:

```json
{
  "detail": "Learner preferences updated.",
  "learner": { "id": 1, "display_name": "Aiman", "avatar_key": "lion" },
  "preferences": {
    "font_size": 22,
    "high_contrast": false,
    "speech_enabled": true,
    "speech_rate": 4
  }
}
```

Only the supplied fields change. The existing `speech_enabled` and
`speech_rate` values are preserved.

8. Click **Aiman** in the avatar list.
   - The child profile should now show Font size **22**, High contrast
     **Off**, Speech enabled **On**, Speech rate **4**.
   - This also confirms that the avatar-selection flow reloads the saved
     preferences from the backend.

**Screenshot points**

- Login page after signing in (signed-in teacher and session controls).
- Network `teacher-login` response showing a `200` with `access`/`refresh`,
  and/or the Console output showing `jwtParts: 3`.
- The learner list under an open classroom session.
- Console `GET /api/learner` → `200`.
- Console `PUT /api/learner/1/preferences` → `200` and the updated JSON.
- Aiman's child profile showing the updated preferences.
- Optional: Network entries for `open-classroom-session`, `GET /api/learner`
  and `PUT /api/learner/1/preferences` with `200`.

---

## Case 5 — Expired JWT is rejected with 401

**Goal:** demonstrate that a correctly signed but expired access token is not
accepted.

The server reads `JWT_ACCESS_TTL_SECONDS` for the access-token lifetime. A
one-second lifetime makes the expiry easy to observe. Because the lifetime is
read at process start, restart the backend with the environment variable set.

1. Stop the backend (`Ctrl+C`). In the same PowerShell window, run:

```powershell
$env:JWT_ACCESS_TTL_SECONDS = "1"
python backend\manage.py runserver 127.0.0.1:8000 --noreload
```

2. In the browser Console on the login page, clear the old browser state and
   then run:

```js
sessionStorage.clear();
```

```js
(async () => {
  const loginResponse = await fetch('/api/auth/teacher-login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username: 'teacher1', password: 'Teach@12345' }),
  });
  const login = await loginResponse.json();
  console.log('login:', loginResponse.status, login.role, 'expires_in=', login.expires_in);

  await new Promise((resolve) => setTimeout(resolve, 2000));

  const check = await fetch('/api/auth/current-session', {
    headers: { Authorization: `Bearer ${login.access}` },
  });
  console.log('after expiry:', check.status,
    check.headers.get('WWW-Authenticate'), await check.text());
})();
```

**Expected**

- Login: `200`, `role: teacher`, `expires_in= 1`.
- After waiting 2 seconds: `401`
  - Header: `WWW-Authenticate: Bearer`
  - Body: `{"error":{"code":"unauthorized","message":"The access token has expired."}}`

3. After taking the screenshot, stop the server and clear the environment
   variable before restarting normally:

```powershell
Remove-Item Env:JWT_ACCESS_TTL_SECONDS
python backend\manage.py runserver 127.0.0.1:8000 --noreload
```

**Screenshot points**

- Console showing the `200` login with `expires_in= 1`.
- Console showing the subsequent `401` and the expired-token body.

The SPA's axios response interceptor also treats any `401` as an expired or
invalid session: it clears the stored tokens and redirects to `/login` with
`reason=session_expired`. The raw `fetch` above is used so the exact backend
rejection and JSON body stay visible.

---

## Automated test evidence

Run the backend test suite from the repository root:

```powershell
python backend\manage.py test tests -v 2
```

The suite uses its own Django test database and a `demo_data` fixture, so it
does not need the development server and does not edit the manual demo data.
Expected summary:

```text
Ran 18 tests in <seconds>
OK
```

The 18 tests in `backend/tests/test_auth_api.py`:

| Test (`UserLoginApiTests`) | What it proves |
|---|---|
| `test_case_1_protected_api_without_login_returns_401` | Case 1: unauthenticated `current-session` and `learner` calls are 401 with the `WWW-Authenticate: Bearer` header. |
| `test_case_2_avatar_selection_without_classroom_session_rejected` | Case 2: teacher login without an open classroom session cannot select an avatar or list learners (403 `classroom_session_required`). |
| `test_case_3_child_cannot_access_another_learners_preferences` | Case 3: child token for learner 1 gets 403 for learners 2 and 999, but 200 for its own preferences. |
| `test_case_4_teacher_login_open_list_update_flow` | Case 4: teacher login returns a JWT-shaped access token and refresh token; opening the session, listing learners and updating learner 1's preferences all return the expected results while other preferences stay intact. |
| `test_case_5_expired_jwt_returns_401` | Case 5: an access token signed with a past `exp` is rejected with 401. |
| `test_seed_teacher_password_is_hashed_not_plaintext` | Password is stored as a PBKDF2-SHA256 hash and the plaintext is not in the hash. |
| `test_bad_credentials_and_missing_fields` | Bad credentials and malformed login payloads are rejected (401/400). |
| `test_inactive_teacher_cannot_login` | A disabled teacher account is refused (403). |
| `test_teacher_current_session_without_open_session` | A teacher with no classroom session sees no active session in `current-session` and cannot use the classroom-only endpoints. |
| `test_child_current_session_and_role_restrictions` | Child current-session data and role restrictions (e.g. child cannot use teacher-only endpoints). |
| `test_closing_session_invalidates_child_token` | Closing the classroom session immediately invalidates the child token. |
| `test_opening_new_session_invalidates_previous_child_token` | Opening a new session replaces the previous one and invalidates the old child token. |
| `test_logout_revokes_tokens_and_closes_session` | Logout revokes the teacher's existing access token (via `token_version`) and closes the classroom session. |
| `test_refresh_returns_working_tokens` | Refresh returns fresh tokens that work for protected calls. |
| `test_forged_access_token_is_rejected` | A token signed with the wrong key is 401. |
| `test_teacher_cannot_access_another_teachers_learner` | Another teacher is 403 for a learner assigned to teacher 1, and learner 1's teacher cannot see/include the other teacher's learner. |
| `test_learner_profile_create_update_and_default_preferences` | Authorised teacher learner creation/update, default preference creation, duplicate avatar rejection and input validation. |
| `test_preference_validation_rejects_out_of_range_values` | Preference range validation rejects out-of-range values and non-empty updates. |

### Running one case only

For a single screenshot-friendly run, for example Case 3:

```powershell
python backend\manage.py test tests.test_auth_api.UserLoginApiTests.test_case_3_child_cannot_access_another_learners_preferences -v 2
```

Replace the final method name with any method from the table.

---

## Optional additional evidence

These checks are not required for Table 7.2 but strengthen the security
section of the report.

### Password is stored as a hash (not plaintext)

```powershell
@'
from django.contrib.auth import get_user_model
teacher = get_user_model().objects.get(username="teacher1")
print("hash algorithm:", teacher.password.split("$")[0])
print("plaintext check:", teacher.check_password("Teach@12345"))
print("wrong password check:", teacher.check_password("wrong-password"))
'@ | python backend\manage.py shell
```

Expected: `pbkdf2_sha256`, `True`, `False`. The fixture stores
`pbkdf2_sha256$1500000$<salt>$<hash>` and never stores `Teach@12345` in the
password field.

### The frontend has no database access

During Cases 2–4, open **Network** with the Fetch/XHR filter and take a
screenshot. Every request is an HTTP call to `/api/...` on the app server.
The frontend source has no database client or database connection string; it
only calls the REST API. Therefore a child cannot bypass the backend by
manipulating frontend state.

### Session lifecycle beyond the five required cases

The automated tests listed above also prove that logout revokes the teacher
token, closing/replacing the classroom session invalidates child tokens, a
forged JWT is rejected, and a teacher cannot reach another teacher's learner.
For a manual browser check, after Case 4 select **Sign out** or **Close
classroom session** and repeat the relevant `fetch` call; the old token is no
longer accepted.

---

## Submission checklist

- [ ] Backend running on `http://127.0.0.1:8000`, frontend on
      `http://127.0.0.1:5173`.
- [ ] Demo database reset to the seed fixture (no classroom session).
- [ ] Case 1: screenshot of the unauthenticated `401` responses.
- [ ] Case 2: screenshot of "No classroom session is open." plus the `403`
      classroom-session response.
- [ ] Case 3: screenshot of Aiman's child view plus the `403` for Siti's
      preferences.
- [ ] Case 4: screenshot of teacher login/JWT, learner list, preference update
      and updated child preferences.
- [ ] Case 5: screenshot of the expired-token `401` response.
- [ ] Terminal screenshot of `Ran 18 tests ... OK`.
- [ ] Optional: hash and Network screenshots for the extra evidence above.

After taking the screenshots, reset the demo database and clear the browser
storage so the next run starts clean:

```powershell
sessionStorage.clear();
```

```powershell
python backend\manage.py flush --noinput
python backend\manage.py loaddata demo_data
```

Do not use the demo password in any real deployment; set `DEBUG=0` and a
private `DJANGO_SECRET_KEY`/`JWT_SIGNING_KEY` as described in the project
`README.md` for production-like use.
