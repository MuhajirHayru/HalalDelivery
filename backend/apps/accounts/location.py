from datetime import timedelta

from django.utils import timezone


LOCATION_STALE_AFTER = timedelta(minutes=1)


def is_location_stale(updated_at):
    return updated_at is None or timezone.now() - updated_at > LOCATION_STALE_AFTER
