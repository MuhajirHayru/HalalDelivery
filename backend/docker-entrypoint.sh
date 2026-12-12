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

if [ "$create_initial_superuser" = true ]; then
    python manage.py create_production_admin
fi

exec gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 4
