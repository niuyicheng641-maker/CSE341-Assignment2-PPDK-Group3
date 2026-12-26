"""Local-only Garden V2 launcher. Open the browser only after binding our own port."""
import os
import webbrowser
from pathlib import Path
from threading import Thread

from django.core.servers.basehttp import ThreadedWSGIServer, WSGIRequestHandler
from django.core.wsgi import get_wsgi_application

ROOT = Path(__file__).resolve().parents[1]
HOST, PORT = "127.0.0.1", 8042


class LocalServer(ThreadedWSGIServer):
    # In particular, do not let Windows reuse a port that another server owns.
    allow_reuse_address = False


def main():
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.demo"
    os.environ.setdefault("DJANGO_DB_PATH", str(ROOT / "member1-demo.sqlite3"))
    app = get_wsgi_application()
    if not (ROOT / "frontend/dist/index.html").is_file():
        raise SystemExit("Missing frontend. Extract the entire V2 ZIP or run npm run build.")
    try:
        server = LocalServer((HOST, PORT), WSGIRequestHandler)
    except OSError as exc:
        raise SystemExit(f"Could not start Garden V2 on port {PORT}. Close any earlier V2 "
                         f"window and retry. No browser opened. {exc}") from exc
    with server:
        server.set_app(app)
        url = f"http://{HOST}:{PORT}/login"
        print(f"Garden V2 ready - {url}", flush=True)
        if not os.environ.get("GARDEN_NO_BROWSER"):
            Thread(target=webbrowser.open_new_tab, args=(url,), daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
