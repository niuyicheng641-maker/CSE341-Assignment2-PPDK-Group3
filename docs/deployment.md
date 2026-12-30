# Host Learning Garden on Vercel

[Open the classroom](https://ppdk-learning-garden-g3.vercel.app/login) · [Local setup](../README.md#run-locally) · [Verification](testing/README.md)

The Vercel project serves a shared classroom for assessment. Its Django function runs in Singapore and uses an isolated PostgreSQL database in the same region. Use fictional profiles only. The local fixture and the hosted teacher have different credentials.

## What runs where

| Request | Component | Responsibility |
| --- | --- | --- |
| `/login`, `/home`, `/activities` and report links | Vue and Vite | Display the built interface and restore a route after a refresh. |
| `/api/…` | [Python function](../api/index.py) | Run Django under [config.cloud](../backend/config/cloud.py). The server checks each session and role. |
| Grades, profiles, awards and progress | PostgreSQL | Keep data across separate function calls. Django commits a graded result, reward and progress record together. |
| Temporary network loss | The learner’s browser | Hold the pending result until its ID is acknowledged. A new sign-in still needs a connection. |

[vercel.json](../vercel.json) keeps the interface and API on the same origin. Static files are served from `frontend/dist`. API responses are private and excluded from the browser’s static asset cache. The Vite build and the Python function both use `database/garden_badges.json`.

## Reproduce the deployment

1. Use a clean checkout of the group build and a separate Vercel project. Choose the **Other** framework preset, the project root and Node.js 24. The repository supplies the build command and output directory. The Python function uses Python 3.12.
2. Create an empty PostgreSQL database with TLS. For a managed service, use a private schema outside the public Data API. Use a migration role for setup and a restricted runtime role for the API. The runtime needs read access to the catalogue, profile and session operations, and permission to insert attempts, rewards and progress. Keep schema ownership and table creation with the migration role.
3. Set the variables below in the server environment. Use the migration connection in a private shell for the one-time setup. Use the application connection for the deployed function. Keep separate data and credentials for other environments.
4. Complete the database steps before sharing the URL. Deploy from the repository root. The [Vercel exclusions](../.vercelignore) omit the local teacher fixture, documentation, local databases and build products.

| Name | Value |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection string with hostname, database and credentials. Use TLS. The hosted settings reject SQLite. |
| `DJANGO_SECRET_KEY` | Unique random value of at least 50 characters. |
| `JWT_SIGNING_KEY` | A different random value of at least 32 characters. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated exact hostnames without schemes, paths or wildcards. Set `127.0.0.1` for a local management command when the environment has no Vercel host variables. |

Generate the two keys independently in a private terminal and store them as separate sensitive variables. Run this command once for each key.

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

The hosted settings also accept exact hostnames from `VERCEL_URL`, `VERCEL_BRANCH_URL` and `VERCEL_PROJECT_PRODUCTION_URL` when present. Use `DJANGO_ALLOWED_HOSTS` for additional domains. A wildcard or an empty host list stops startup.

## PostgreSQL connections

A direct database address can be IPv6-only. Use the [transaction pooler](https://supabase.com/docs/guides/database/connecting-to-postgres) for the serverless application when its network requires IPv4. Copy the exact pooler hostname from the provider. The port is 6543 for Supabase transaction mode. The shared pooler username combines the database role and project reference with a dot. Use a direct or session connection for migrations.

The [cloud settings](../backend/config/cloud.py) turn off persistent connections, server-side cursors and prepared statements. A transaction can use a different PostgreSQL session from the preceding request. Each graded submission still commits or rolls back as a unit.

## Set up the database once

Use Python 3.12 and the four environment values from the previous section. Verify the target database before migration. From the directory containing `backend` and `requirements.txt` run the following.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe backend/manage.py check --settings=config.cloud
.\.venv\Scripts\python.exe backend/manage.py migrate --settings=config.cloud
.\.venv\Scripts\python.exe backend/manage.py prepare_classroom --username reviewer --settings=config.cloud
```

The final command asks for a new hidden password of at least 16 characters and confirms it. It creates three fictional profiles and the 21 activity sets. It refuses the public local fixture username and an existing classroom. On later releases run the migrations only. Keep `demo_data.json` and the documented local demo account off the hosted database.

## Check before sharing

Run these checks on the assigned HTTPS hostname with an authorised teacher account. Use the same learner and compare the latest attempt in each report.

- Open `/login` in a fresh browser. The page and pictures should load. A direct unauthenticated request to `/api/dashboard` should return HTTP 401 and JSON.
- Use the new hosted account to open a classroom. Select Siti. A child session should get HTTP 403 when requesting the teacher dashboard.
- Open Play & learn, refresh and start Count together. Give one incorrect first choice, then complete the first question and the remaining two correctly. Interrupt the network only after the exercise has loaded. Finish, reconnect and check the pending count clears.
- Confirm that one result reached My progress and the teacher report. A fresh example should show 67%, two stars and Number Star. Sign out, sign in again and confirm the record persists. Check CSV export and print preview.
- Reload a report URL directly. The server should return the Vue shell. Check that API requests return JSON and response headers include `private, no-store`. Confirm a non-existent API path is never served as a successful HTML page.

If static pages work but API calls fail, check the function logs and the four server settings. HTTP 400 may indicate an unrecognised host. A database connection error calls for checking the database address, TLS and provider access. Keep credentials out of diagnostic messages. Avoid storing classroom data in a function’s temporary filesystem.

## Implementation references

The hosting layout uses the [Vercel Python runtime](https://vercel.com/docs/functions/runtimes/python) and [same-origin rewrites](https://vercel.com/docs/rewrites). Use the [Django deployment checklist](https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/) when reviewing a real hosting environment.
