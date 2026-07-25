from celery import shared_task
from django.utils import timezone
from .models import Referral


@shared_task
def expire_unused_referrals():
    cutoff = timezone.now() - timezone.timedelta(days=30)
    Referral.objects.filter(created_at__lt=cutoff, is_used=False).delete()
