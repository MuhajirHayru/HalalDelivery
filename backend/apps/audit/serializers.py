from rest_framework import serializers
from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source='actor.email', read_only=True)

    class Meta:
        model = AuditLog
        fields = ('id', 'actor', 'actor_email', 'action', 'content_type', 'object_id', 'object_repr', 'changes', 'ip_address', 'user_agent', 'created_at')
        read_only_fields = ('id', 'created_at')
