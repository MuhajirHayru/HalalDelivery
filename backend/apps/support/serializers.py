from rest_framework import serializers
from .models import SupportTicket, SupportMessage, FAQ


class SupportTicketSerializer(serializers.ModelSerializer):
    assignee_email = serializers.CharField(source='assignee.email', read_only=True)

    class Meta:
        model = SupportTicket
        fields = ('id', 'user', 'subject', 'description', 'status', 'priority', 'assignee', 'assignee_email', 'resolved_at', 'metadata', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'created_at', 'updated_at')


class SupportMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportMessage
        fields = ('id', 'ticket', 'user', 'message', 'is_internal', 'attachments', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ('id', 'question', 'answer', 'category', 'is_published', 'sort_order', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
