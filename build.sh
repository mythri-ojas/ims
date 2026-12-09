#!/usr/bin/env bash

set -o errexit

# Install production dependencies (requirements.txt -> requirements/production.txt)
pip install -r requirements.txt

# Ensure production settings during build steps
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.production}"

# Apply database migrations (DATABASE_URL must be set on Render before build)
python manage.py migrate --noinput

# Collect static files for WhiteNoise
python manage.py collectstatic --noinput


DATABASE_URL="$DIRECT_DATABASE_URL" \
    python manage.py migrate --noinput
    