"""Liveness check for the hosting platform (the path Render probes after a deploy)."""
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@never_cache
@require_GET
def health(request):
    # Always answers 200 so the platform keeps the service live and this
    # endpoint stays reachable; a database problem is reported, not hidden.
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        database = 'ok'
    except Exception:  # noqa: BLE001 - any driver error means "not available"
        database = 'unavailable'
    return JsonResponse({'status': 'ok', 'service': 'halaldelivery-api', 'database': database})
