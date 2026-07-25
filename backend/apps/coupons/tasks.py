from celery import shared_task
from django.utils import timezone
from .models import Coupon


@shared_task
def expire_coupons():
    now = timezone.now()
    Coupon.objects.filter(valid_to__lt=now, is_active=True).update(is_active=False)
