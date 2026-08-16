from rest_framework import serializers

from .models import SupportTicket, SupportMessage, SupportFAQ


class SupportMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.full_name', read_only=True)
    sender_role = serializers.CharField(source='sender.role', read_only=True)

    class Meta:
        model = SupportMessage
        fields = ('id', 'ticket', 'sender', 'sender_name', 'sender_role', 'body', 'created_at')
        read_only_fields = ('id', 'ticket', 'sender', 'created_at')


class SupportTicketSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    assigned_name = serializers.CharField(source='assigned_to.full_name', read_only=True)
    messages = SupportMessageSerializer(many=True, read_only=True)

    class Meta:
        model = SupportTicket
        fields = ('id', 'user', 'user_name', 'user_email', 'assigned_to', 'assigned_name',
                  'order', 'subject', 'message', 'category', 'status', 'priority',
                  'messages', 'resolved_at', 'closed_at', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'user_name', 'user_email', 'assigned_name',
                            'messages', 'resolved_at', 'closed_at', 'created_at', 'updated_at')


class SupportTicketCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportTicket
        fields = ('subject', 'message', 'category', 'order', 'priority')
        read_only_fields = ('status',)

    def validate(self, attrs):
        order = attrs.get('order')
        if order is not None and order.customer_id != self.context['request'].user.id:
            raise serializers.ValidationError({'order': 'You can only open tickets referencing your own orders'})
        return attrs


class SupportFAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = SupportFAQ
        fields = ('id', 'category', 'question', 'answer', 'sort_order', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')
