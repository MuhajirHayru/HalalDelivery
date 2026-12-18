import json
from urllib.parse import parse_qs

from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth import get_user_model

User = get_user_model()


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    """Real-time notification channel for a single user.

    Authenticates through the standard session middleware (web) or a JWT
    access token passed as ``?token=<access>`` in the WebSocket URL (mobile).
    Every authenticated user is added to ``user_{id}_notifications``.
    """

    async def connect(self):
        user = self.scope.get('user')
        if user is None or user.is_anonymous:
            user = await self._user_from_token()
        if user is None:
            await self.close()
            return
        self.user = user
        self.group_name = f'user_{self.user.id}_notifications'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def _user_from_token(self):
        query = parse_qs(self.scope.get('query_string', b'').decode('utf-8'))
        token = (query.get('token') or [None])[0]
        if not token:
            return None
        from rest_framework_simplejwt.tokens import AccessToken
        try:
            access = AccessToken(token)
            user = await User.objects.aget(pk=access['user_id'])
        except Exception:
            return None
        # Same rule as the REST API: accounts awaiting approval get no live updates.
        return user if user.status == 'ACTIVE' else None

    async def notification_message(self, event):
        await self.send_json(event['message'])
