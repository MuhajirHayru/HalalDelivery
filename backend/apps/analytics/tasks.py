from celery import shared_task
from django.utils import timezone
from django.db.models import Sum
from .models import AnalyticsEvent, DailyAnalytics, RestaurantAnalytics, RiderAnalytics


@shared_task
def calculate_daily_analytics():
    today = timezone.now().date()
    for event_type in AnalyticsEvent.EventType.values:
        count = AnalyticsEvent.objects.filter(created_at__date=today, event_type=event_type).count()
        DailyAnalytics.objects.update_or_create(
            date=today,
            event_type=event_type,
            defaults={'count': count},
        )


@shared_task
def compute_restaurant_analytics():
    pass


@shared_task
def compute_rider_analytics():
    pass


@shared_task
def generate_weekly_reports():
    pass
