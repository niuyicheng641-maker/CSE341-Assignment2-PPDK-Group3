"""Same-origin WSGI entry point for Vercel's Python function at /api."""
import os
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode

from django.core.wsgi import get_wsgi_application

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND))
os.environ["DJANGO_SETTINGS_MODULE"] = "config.cloud"
django = get_wsgi_application()


def application(environ, start_response):
    # Some routing adapters keep the original path. Others expose the function
    # destination. Resolve only the latter, leaving normal API requests intact.
    query = parse_qsl(environ.get("QUERY_STRING", ""), keep_blank_values=True)
    routes = [value for key, value in query if key == "ppdk_route"]
    if routes:
        if (environ.get("PATH_INFO", "").rstrip("/") in {"/api", "/api/index"}
                and len(routes) == 1 and re.fullmatch(r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*", routes[0])):
            environ["PATH_INFO"] = "/api/" + routes[0]
        environ["QUERY_STRING"] = urlencode([(key, value) for key, value in query if key != "ppdk_route"])
    return django(environ, start_response)
