from celery import shared_task
from django.utils import timezone
from .models import SupportTicket


@shared_task
def notify_support_on_ticket_creation(ticket_id):
    pass
