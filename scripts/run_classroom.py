"""Start the bundled Vue build and an isolated fictional classroom on loopback."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import venv
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend" / "dist"
DATABASE = ROOT / "classroom-demo.sqlite3"
HOST = "127.0.0.1"


def bootstrap(argv):
    """Keep demo dependencies out of the system Python installation."""
    folder = ROOT / ".classroom-venv"
    executable = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not executable.is_file():
        print("Preparing a private Python environment for Learning Garden...", flush=True)
        venv.EnvBuilder(with_pip=True).create(folder)
    manifest = ROOT / "requirements.txt"
    version = hashlib.sha256(manifest.read_bytes()).hexdigest()
    marker = folder / ".requirements-installed"
    if not marker.is_file() or marker.read_text(encoding="ascii") != version:
        print("Installing the project packages. The first run may need internet access.", flush=True)
        subprocess.run([str(executable), "-m", "pip", "install", "--disable-pip-version-check",
                        "-r", str(manifest)], check=True)
        marker.write_text(version, encoding="ascii")
    return subprocess.call([str(executable), str(Path(__file__).resolve()), *argv])


def setup():
    sys.path.insert(0, str(BACKEND))
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.demo"
    os.environ["DJANGO_DB_PATH"] = str(DATABASE)
    from django.core.management import call_command
    from django.core.wsgi import get_wsgi_application
    from django.db import transaction

    application = get_wsgi_application()
    from models.learner import Learner
    from models.learning import Activity
    from models.teacher import Teacher

    call_command("migrate", interactive=False, verbosity=0)
    with transaction.atomic():
        if not (Teacher.objects.exists() or Learner.objects.exists() or Activity.objects.exists()):
            call_command("loaddata", "demo_data", "activities", verbosity=0)
        if not Teacher.objects.filter(username="teacher1").exists() or not Activity.objects.exists():
            raise SystemExit("Classroom data is incomplete. Your file was left in place. "
                             "Extract a new copy of the source ZIP to start a fresh demo.")
    return application


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Verify setup and exit without opening a browser.")
    ap.add_argument("--no-browser", action="store_true", help="Print the URL without opening it.")
    ap.add_argument("--port", type=int, default=8050, help="Try this port first. Use 0 for a free port.")
    ap.add_argument("--bootstrap", action="store_true", help="Create or reuse the demo virtual environment.")
    args = ap.parse_args()
    if not 0 <= args.port <= 65535:
        ap.error("Choose a port between 0 and 65535.")
    if not (FRONTEND / "index.html").is_file() or not (FRONTEND / "assets").is_dir():
        raise SystemExit("Build the Vue frontend first or extract the full source ZIP. See README.md.")
    if args.bootstrap:
        return bootstrap([a for a in sys.argv[1:] if a != "--bootstrap"])
    print("Preparing the local demonstration database...", flush=True)
    app = setup()
    from django.core.management import call_command
    from django.db import connections
    from garden_demo import LocalServer, WSGIRequestHandler

    try:
        if args.check:
            from django.test import Client
            call_command("check")
            client = Client(HTTP_HOST=HOST)
            if client.get("/login").status_code != 200 or client.get("/api/dashboard").status_code != 401:
                raise SystemExit("The local website or the access check failed.")
            print("Local classroom ready. The sign-in page is available and reports require authentication.")
            return 0
        try:
            server = LocalServer((HOST, args.port), WSGIRequestHandler)
        except OSError:
            server = LocalServer((HOST, 0), WSGIRequestHandler)
        with server:
            server.set_app(app)
            url = f"http://{HOST}:{server.server_port}/login"
            print(f"Learning Garden is ready at {url}", flush=True)
            print("Use the fictional teacher login in docs/member2.md. Keep this window open. "
                  "Press Ctrl+C to stop.", flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                print("\nClassroom closed.")
    finally:
        connections.close_all()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
