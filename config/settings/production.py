import dj_database_url
from django.core.exceptions import ImproperlyConfigured

from .base import *

# Hard override — never allow DEBUG in production even if env is mis-set.
DEBUG = False


def _csv_env(*names: str) -> list[str]:
    """Return the first non-empty comma-separated env value among names."""
    for name in names:
        raw = env.str(name, default="").strip()
        if raw:
            return [part.strip() for part in raw.split(",") if part.strip()]
    return []


ALLOWED_HOSTS = _csv_env("DJANGO_ALLOWED_HOSTS", "ALLOWED_HOSTS")

# Render injects this automatically; keeps host valid when the *.onrender.com URL changes.
RENDER_EXTERNAL_HOSTNAME = env.str("RENDER_EXTERNAL_HOSTNAME", default="").strip()
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

CSRF_TRUSTED_ORIGINS = _csv_env(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    "CSRF_TRUSTED_ORIGINS",
)
if RENDER_EXTERNAL_HOSTNAME:
    render_origin = f"https://{RENDER_EXTERNAL_HOSTNAME}"
    if render_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(render_origin)

if not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "Set DJANGO_ALLOWED_HOSTS (or ALLOWED_HOSTS), e.g. "
        "ims.mythriojas.in,your-service.onrender.com"
    )

database_url = env.str("DATABASE_URL", default="").strip()
if not database_url:
    raise ImproperlyConfigured("DATABASE_URL is required in production (Neon PostgreSQL).")

DATABASES = {
    "default": dj_database_url.parse(
        database_url,
        conn_max_age=env.int("DJANGO_CONN_MAX_AGE", default=0),
        ssl_require=True,
    )
}

engine = DATABASES["default"].get("ENGINE", "")
if "postgresql" not in engine and "postgres" not in engine:
    raise ImproperlyConfigured(
        "Production DATABASE_URL must use PostgreSQL (Neon). "
        "SQLite and other engines are not allowed."
    )

# Safer with Neon connection poolers.
DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True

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
