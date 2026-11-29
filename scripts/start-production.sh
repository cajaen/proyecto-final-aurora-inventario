#!/bin/sh
set -eu

python manage.py migrate --noinput --no-color
python manage.py collectstatic --noinput --no-color
python manage.py bootstrap_admin --no-color

exec gunicorn config.wsgi:application \
  --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-2}" \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
