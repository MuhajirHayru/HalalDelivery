"""
Celery configuration for HalalDelivery.
"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('halaldelivery')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'clean-expired-otps': {
        'task': 'apps.authentication.tasks.clean_expired_otps',
        'schedule': crontab(minute='*/30'),
    },
    'update-rider-locations': {
        'task': 'apps.riders.tasks.update_rider_locations',
        'schedule': crontab(minute='*/1'),
    },
    'process-scheduled-orders': {
        'task': 'apps.orders.tasks.process_scheduled_orders',
        'schedule': crontab(minute='*/5'),
    },
    'calculate-analytics': {
        'task': 'apps.analytics.tasks.calculate_daily_analytics',
        'schedule': crontab(hour=2, minute=0),
    },
    'send-order-reminders': {
        'task': 'apps.orders.tasks.send_order_reminders',
        'schedule': crontab(minute='*/15'),
    },
    'clean-expired-tokens': {
        'task': 'apps.authentication.tasks.clean_blacklisted_tokens',
        'schedule': crontab(hour=3, minute=0),
    },
    'process-refunds': {
        'task': 'apps.payments.tasks.process_pending_refunds',
        'schedule': crontab(minute='*/10'),
    },
    'sync-loyalty-points': {
        'task': 'apps.loyalty.tasks.sync_loyalty_points',
        'schedule': crontab(hour=1, minute=0),
    },
    'generate-weekly-reports': {
        'task': 'apps.analytics.tasks.generate_weekly_reports',
        'schedule': crontab(hour=0, minute=0, day_of_week=1),
    },
}

app.conf.task_routes = {
    'apps.notifications.tasks.*': {'queue': 'notifications'},
    'apps.orders.tasks.*': {'queue': 'orders'},
    'apps.analytics.tasks.*': {'queue': 'analytics'},
    'apps.payments.tasks.*': {'queue': 'payments'},
}
