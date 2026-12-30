"""Hosted settings. Missing secrets or a persistent database stop startup."""
import os
from urllib.parse import urlsplit

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F403


def required(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Set {name} in the server environment.")
    return value


DEBUG = False
SECRET_KEY = required("DJANGO_SECRET_KEY")
JWT_SIGNING_KEY = required("JWT_SIGNING_KEY")
if (len(SECRET_KEY) < 50 or SECRET_KEY.startswith("django-insecure-")
        or len(JWT_SIGNING_KEY) < 32 or SECRET_KEY == JWT_SIGNING_KEY):
    raise ImproperlyConfigured("Use separate random Django and JWT keys.")

hosts = [h.strip() for h in os.getenv("DJANGO_ALLOWED_HOSTS", "").split(",") if h.strip()]
hosts += [os.environ[name] for name in ("VERCEL_URL", "VERCEL_BRANCH_URL",
                                        "VERCEL_PROJECT_PRODUCTION_URL") if os.getenv(name)]
ALLOWED_HOSTS = list(dict.fromkeys(hosts))
if not hosts or any("*" in h or "/" in h or h.startswith(".") for h in hosts):
    raise ImproperlyConfigured("Configure exact allowed hostnames without schemes or wildcard entries.")

url = required("DATABASE_URL")
location = urlsplit(url)
if location.scheme not in ("postgres", "postgresql") or not location.hostname or not location.path.strip("/"):
    raise ImproperlyConfigured("DATABASE_URL must specify a PostgreSQL host and database.")
db = dj_database_url.parse(url, conn_max_age=0)
options = db.setdefault("OPTIONS", {})
if location.hostname not in {"localhost", "127.0.0.1", "::1"}:
    if options.get("sslmode") not in ("require", "verify-ca", "verify-full"):
        options["sslmode"] = "require"
# A transaction pool can hand the next query to a different PostgreSQL session.
options["prepare_threshold"] = None
options.setdefault("connect_timeout", 8)
db["DISABLE_SERVER_SIDE_CURSORS"] = True
DATABASES = {"default": db}
del url, location, db, options

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 3600
SECURE_CONTENT_TYPE_NOSNIFF = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_REFERRER_POLICY = "same-origin"
MIDDLEWARE = [*MIDDLEWARE, "django.middleware.csrf.CsrfViewMiddleware",
              "django.middleware.clickjacking.XFrameOptionsMiddleware",
              "config.cloud.PrivateAPI"]


class PrivateAPI:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["Cache-Control"] = "private, no-store"
        return response
