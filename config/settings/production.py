from django.core.exceptions import ImproperlyConfigured

from .base import *

# Hard override — never allow DEBUG in production even if env is mis-set.
DEBUG = False

ALLOWED_HOSTS = env.list(
    "DJANGO_ALLOWED_HOSTS",
    default=[],
)

CSRF_TRUSTED_ORIGINS = env.list(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    default=[],
)

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"

SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Neon PostgreSQL only — no SQLite fallback in production.
_db = env.db("DATABASE_URL")
_engine = _db.get("ENGINE", "")
if "postgresql" not in _engine and "postgres" not in _engine:
    raise ImproperlyConfigured(
        "Production DATABASE_URL must use PostgreSQL (Neon). "
        "SQLite and other engines are not allowed."
    )

_options = dict(_db.get("OPTIONS") or {})
_options.setdefault("sslmode", "require")
_db["OPTIONS"] = _options
_db["CONN_MAX_AGE"] = env.int("DJANGO_CONN_MAX_AGE", default=60)

DATABASES = {
    "default": _db,
}
