# OjasIMS deployment guide

**Organization:** Mythri Ojas Technologies Pvt Ltd  
**Repository:** [mythri-ojas/ims](https://github.com/mythri-ojas/ims)  
**Custom domain:** `ims.mythriojas.in`  
**Hosting:** Render Web Service · **Database:** Neon PostgreSQL · **Static files:** WhiteNoise · **WSGI:** Gunicorn

> **Operator rule:** Do not connect to live Neon, apply production migrations, create production users, push/merge, or deploy without explicit approval from the project owner.

## Branch model

| Branch | Purpose |
| --- | --- |
| `feature/*` | Feature work (example: `feature/deployment-setup`) |
| `develop` | Integration / staging |
| `main` | Production (Render auto-deploy target) |

Typical flow: `feature/*` → PR → `develop` → PR → `main`.

## Exact Render commands

| Item | Value |
| --- | --- |
| Build command | `bash build.sh` |
| Start command | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` |
| Python version | `3.13.9` |
| Settings module | `config.settings.production` |
| WSGI application | `config.wsgi:application` |
| Health check path | `/health/` |

`build.sh` installs dependencies from `requirements.txt`, runs `python manage.py migrate --noinput`, then `python manage.py collectstatic --noinput`.

## Required environment variables

Set these in the Render dashboard (never commit real values).  
Templates: [`.env.example`](../.env.example) (local) and [`.env.production.example`](../.env.production.example) (Render).

| Variable | Example / notes |
| --- | --- |
| `PYTHON_VERSION` | `3.13.9` |
| `DJANGO_SETTINGS_MODULE` | `config.settings.production` |
| `DJANGO_SECRET_KEY` | Strong random secret (alias: `SECRET_KEY`) |
| `DJANGO_DEBUG` | `False` (production also hard-forces `DEBUG = False`) |
| `DATABASE_URL` | Neon URL including `sslmode=require` |
| `DJANGO_ALLOWED_HOSTS` | `ims.mythriojas.in,<your-service>.onrender.com` (alias: `ALLOWED_HOSTS`) |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | matching `https://...` origins (alias: `CSRF_TRUSTED_ORIGINS`) |
| `DIRECT_DATABASE_URL` | Optional Neon direct URL for `build.sh` migrate |
| `DJANGO_CONN_MAX_AGE` | Optional; default `0` (safer with Neon pooler) |

`RENDER_EXTERNAL_HOSTNAME` is injected by Render and appended to allowed hosts / CSRF origins automatically.

Production settings reject non-PostgreSQL `DATABASE_URL` values. There is **no SQLite fallback** in production.

## Neon PostgreSQL

1. Create or select a Neon project/branch for production (separate from experimental branches).
2. Copy the connection string and ensure it includes `sslmode=require`.
3. Set `DATABASE_URL` on Render **before** the first successful build (migrations run during build).
4. Do not apply experimental migrations to the shared production database without approval.

## GoDaddy custom domain (`ims.mythriojas.in`)

1. Deploy the service on Render and note the default host (example: `ims-1-vo3i.onrender.com`).
2. In Render → service → **Custom Domains**, add `ims.mythriojas.in` and follow Render’s DNS instructions.
3. In GoDaddy DNS for `mythriojas.in`, create a **CNAME**:
   - Host: `ims`
   - Points to: the Render target hostname shown in the dashboard
4. Wait for DNS propagation and Render TLS certificate issuance.
5. Confirm `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` include the custom domain (Render hostname is also appended via `RENDER_EXTERNAL_HOSTNAME`).

## Static files (WhiteNoise)

- App static assets live under `static/` and app `static/` folders.
- Build runs `collectstatic` into `staticfiles/`.
- WhiteNoise middleware serves compressed static files in production.
- `staticfiles/` is gitignored and must not be committed.

## Media / uploads / receipts (persistent storage)

- `MEDIA_ROOT` uses local filesystem storage.
- Render’s disk is **ephemeral** (especially on Free): uploaded files are lost on redeploy/restart.
- There are currently no production `FileField` upload workflows required for go-live of enquiry CRUD.
- Before enabling student documents, payment receipt PDFs, or any durable uploads, attach persistent object storage (for example S3-compatible) and update Django storage settings.
- Do not rely on Render Free local disk for live payments or receipts.

## Migration readiness

Migrations present and expected on first production migrate:

- `accounts` — custom user + roles
- `courses` — course catalog + default course seed
- `enquiries` — enquiry + follow-up models
- Django built-ins — `admin`, `auth`, `contenttypes`, `sessions`

Scaffold apps without model migrations yet: admissions, batches, finance, certificates, reports, audit.

## Security checklist

Before calling a production deploy “ready”:

- [ ] `DEBUG` is False in production
- [ ] `DJANGO_SECRET_KEY` is unique and not committed
- [ ] `DATABASE_URL` is Neon Postgres with SSL; not committed
- [ ] `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` match live hostnames
- [ ] HTTPS redirect, secure cookies, HSTS, and proxy SSL header enabled
- [ ] `.env` is gitignored
- [ ] Local verification: `python manage.py check`
- [ ] Deploy check (dummy env only, no live Neon required for syntax/security warnings):  
  `DJANGO_SETTINGS_MODULE=config.settings.production` with placeholder secret/hosts/Postgres URL → `python manage.py check --deploy`
- [ ] Tests: `pytest` or `python manage.py test`
- [ ] Health: `GET /health/` returns `ok` without authentication

## Local verification (safe)

```powershell
# From project root with venv active
python manage.py check
python manage.py test
# or: pytest
```

For `check --deploy` without touching live Neon, use a **dummy** Postgres URL and never point at production credentials from a shared machine unless approved.

## Blueprint file

Repository [`render.yaml`](../render.yaml) defines the web service, build/start commands, health check, and non-secret env defaults. Set `DATABASE_URL` manually in Render (`sync: false`).

## Approval gates

Do **not** without explicit owner approval:

1. Connect tools/agents to the live Neon production database
2. Run production migrations outside the approved Render build
3. Create production superusers
4. Push feature branches or merge to `develop` / `main`
5. Trigger Render deploy or change GoDaddy DNS
