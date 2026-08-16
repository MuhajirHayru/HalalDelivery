from rest_framework import serializers
from .models import Conversation, ChatMessage, ChatAttachment


class ChatAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatAttachment
        fields = ('id', 'message', 'file', 'file_type', 'file_size', 'created_at')


class ChatMessageSerializer(serializers.ModelSerializer):
    attachments = ChatAttachmentSerializer(many=True, read_only=True)
    sender_email = serializers.CharField(source='sender.email', read_only=True)

    class Meta:
        model = ChatMessage
        fields = ('id', 'conversation', 'sender', 'sender_email', 'message_type', 'content', 'metadata',
                  'is_read', 'read_at', 'attachments', 'created_at', 'updated_at')
        read_only_fields = ('id', 'sender', 'created_at', 'updated_at')


class ConversationSerializer(serializers.ModelSerializer):
    last_message = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    unread = serializers.SerializerMethodField()
    other_participant = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ('id', 'participants', 'is_active', 'last_message', 'name', 'unread',
                  'other_participant', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

    def _other(self, obj):
        user = self.context['request'].user if 'request' in self.context else None
        for participant in obj.participants.all():
            if participant.id != getattr(user, 'id', None):
                return participant
        return None

    def get_name(self, obj):
        other = self._other(obj)
        if other is not None:
            return other.full_name or other.email
        return 'Support'

    def get_other_participant(self, obj):
        other = self._other(obj)
        if other is None:
            return None
        return {
            'id': other.id,
            'full_name': other.full_name or '',
            'email': other.email,
            'avatar': other.avatar.url if other.avatar else '',
        }

    def get_unread(self, obj):
        user = self.context['request'].user if 'request' in self.context else None
        if user is None:
            return 0
        return obj.messages.filter(is_read=False).exclude(sender=user).count()

    def get_last_message(self, obj):
        last = obj.messages.last()
        if last:
            return ChatMessageSerializer(last).data
        return None


class ChatMessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ('conversation', 'message_type', 'content', 'metadata')

    def create(self, validated_data):
        validated_data['sender'] = self.context['request'].user
        return super().create(validated_data)
