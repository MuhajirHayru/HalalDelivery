import logging
from datetime import datetime

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Notification, NotificationChannel

logger = logging.getLogger(__name__)


def notify_user(user, notification_type, title, body='', data=None, channel=NotificationChannel.IN_APP):
    """Create a notification for a user and broadcast it over the WebSocket group.

    Returns the Notification instance, or None when the user is invalid.
    """
    if user is None or not getattr(user, 'is_authenticated', False):
        return None

    notification = Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        body=body,
        data=data or {},
        channel=channel,
    )

    try:
        layer = get_channel_layer()
        if layer is not None:
            async_to_sync(layer.group_send)(
                f'user_{user.id}_notifications',
                {
                    'type': 'notification_message',
                    'message': {
                        'id': str(notification.id),
                        'notification_type': notification.notification_type,
                        'title': notification.title,
                        'body': notification.body,
                        'data': notification.data,
                        'is_read': notification.is_read,
                        'created_at': notification.created_at.isoformat(),
                    },
                },
            )
    except Exception:
        logger.exception('Failed to broadcast notification to user %s', user.id)

    return notification
