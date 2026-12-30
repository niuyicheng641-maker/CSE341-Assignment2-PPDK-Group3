# Modularity and extensibility evidence

The view reads an ordered list of exercises. A step carries a prompt, picture, labelled choices and a zero-based correct index. The same view handles one or more steps, feedback, retry and submission. The result component accepts score, total, stars and save state independently of the exercise type. The controller validates the request, Activity Service checks the selected child and grades histories, Reward Service applies the star rule, and the repository handles persistence.

## Reproduce a data-only extension
First letters (07-first) is an additional literacy exercise. To show the transition from six to seven, run these commands from the root on a NEW throwaway database (PowerShell). Stop the old demo server first. Keep the same terminal for the server.

    $env:DJANGO_DB_PATH="$PWD\extension-demo.sqlite3"
    python backend/manage.py migrate
    python -c "import json,pathlib; p=pathlib.Path('database/seed/activities.json'); pathlib.Path('six.json').write_text(json.dumps(json.loads(p.read_text(encoding='utf8'))[:6]),encoding='utf8')"
    python backend/manage.py loaddata demo_data six.json
    python backend/manage.py runserver 127.0.0.1:8000 --noreload

Run the Vite frontend from the second terminal as described in README-Member1.md. Sign in and show the six Start cards. Stop this server with Ctrl+C, then run:

    python backend/manage.py loaddata activities
    python backend/manage.py runserver 127.0.0.1:8000 --noreload

Refresh the page. All seven exercises are now available at each of the three levels. At Start, complete First letters and replay Count together. No change to the renderer, routes, scoring or rewards is needed. Use a new activity ID when revising an existing answer key. Different interaction types, such as free drawing, require a new renderer and validation rules.

Automated evidence: test_extension registers an additional exercise in a temporary test database, submits it and the original, and verifies both awards. test_catalog submits every fixture. test_retry checks that a repeated submission cannot duplicate stars.

    python backend/manage.py test tests -v 2
    cd frontend
    npm run build

Optional browser regression test: install Python playwright and its Chromium browser. With a fresh seeded database and the built demo running on port 8042, run python docs/member1/smoke.py from the repository root. For Vite, set GARDEN_URL to http://127.0.0.1:5173 with the API running on port 8000. It adds demo attempts. Set CAPTURE=1 to regenerate screenshots.
