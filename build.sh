#!/usr/bin/env bash

set -o errexit

# Install production dependencies
pip install -r requirements.txt

# Ensure production settings during build steps
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.production}"

# Apply migrations once.
# For Neon pooler URLs, set DIRECT_DATABASE_URL (non-pooled) for migrate reliability.
if [ -n "${DIRECT_DATABASE_URL:-}" ]; then
  DATABASE_URL="$DIRECT_DATABASE_URL" python manage.py migrate --noinput
else
  python manage.py migrate --noinput
fi

# Collect static files for WhiteNoise
python manage.py collectstatic --noinput
