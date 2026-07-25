from rest_framework import serializers
from .models import Session


class SessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Session
        fields = ('id', 'user', 'session_key', 'ip_address', 'user_agent', 'device_info', 'is_active', 'expires_at', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
