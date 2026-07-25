from rest_framework import serializers
from .models import Notification, NotificationTemplate, PushNotification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'user', 'notification_type', 'title', 'body', 'data', 'is_read', 'read_at', 'channel', 'created_at')
        read_only_fields = ('id', 'created_at')


class NotificationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('notification_type', 'title', 'body', 'data', 'channel')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = ('id', 'name', 'notification_type', 'title_template', 'body_template', 'channel', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class PushNotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = PushNotification
        fields = ('id', 'user', 'notification', 'device_token', 'title', 'body', 'data', 'is_sent', 'sent_at', 'created_at')
        read_only_fields = ('id', 'created_at')
