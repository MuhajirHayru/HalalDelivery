from celery import shared_task
from django.utils import timezone
from .models import LoyaltyPoint


@shared_task
def sync_loyalty_points():
    pass


@shared_task
def expire_old_points():
    LoyaltyPoint.objects.filter(expires_at__lt=timezone.now(), transaction_type='EARNED').delete()
