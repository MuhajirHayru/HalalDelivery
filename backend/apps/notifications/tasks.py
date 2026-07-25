from celery import shared_task
from django.conf import settings


@shared_task
def send_push_notification(user_id, title, body, data=None):
    pass


@shared_task
def send_email_notification(user_id, subject, body):
    pass
