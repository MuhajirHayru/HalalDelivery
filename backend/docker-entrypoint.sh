#!/bin/sh
set -eu

case "${CREATE_INITIAL_SUPERUSER:-false}" in
    true|1)
        create_initial_superuser=true
        ;;
    false|0|'')
        create_initial_superuser=false
        ;;
    *)
        printf '%s\n' 'CREATE_INITIAL_SUPERUSER must be true, false, 1, or 0.' >&2
        exit 1
        ;;
esac

# Every deploy starts a fresh container, so the database schema is brought up
# to date here, once, before the server starts. A new database may still be
# waking up, so give it up to a minute.
printf '%s\n' 'Waiting for the database...'
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings}"
attempts=0
until python -c "import django; django.setup(); from django.db import connection; connection.ensure_connection()" >/dev/null 2>&1; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 30 ]; then
        printf '%s\n' 'Database not reachable, stopping.' >&2
        exit 1
    fi
    sleep 2
done
python manage.py migrate --noinput

if [ "$create_initial_superuser" = true ]; then
    python manage.py create_production_admin
fi

# The ASGI server serves both the HTTP API and the WebSocket endpoints (/ws/).
exec daphne -b 0.0.0.0 -p "${PORT:-8000}" config.asgi:application
