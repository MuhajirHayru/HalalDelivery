from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone

from .models import Conversation, ChatMessage, ChatAttachment
from .serializers import ConversationSerializer, ChatMessageSerializer, ChatMessageCreateSerializer, ChatAttachmentSerializer
from .permissions import IsConversationParticipant


class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated, IsConversationParticipant]

    def get_queryset(self):
        return Conversation.objects.filter(participants=self.request.user, is_active=True).order_by('-updated_at')

    def perform_create(self, serializer):
        conversation = serializer.save()
        conversation.participants.add(self.request.user)

    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        conversation = self.get_object()
        messages = conversation.messages.all().order_by('created_at')
        serializer = ChatMessageSerializer(messages, many=True)
        return Response(serializer.data)


class ChatMessageViewSet(viewsets.ModelViewSet):
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated, IsConversationParticipant]

    def get_serializer_class(self):
        if self.action == 'create':
            return ChatMessageCreateSerializer
        return ChatMessageSerializer

    def get_queryset(self):
        conversation_id = self.request.query_params.get('conversation_id')
        return ChatMessage.objects.filter(conversation_id=conversation_id).order_by('created_at') if conversation_id else ChatMessage.objects.none()

    def perform_create(self, serializer):
        serializer.save()
        conversation = serializer.validated_data['conversation']
        conversation.updated_at = timezone.now()
        conversation.save(update_fields=['updated_at'])


class ChatAttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = ChatAttachmentSerializer
    permission_classes = [IsAuthenticated, IsConversationParticipant]

    def get_queryset(self):
        message_id = self.request.query_params.get('message_id')
        return ChatAttachment.objects.filter(message_id=message_id) if message_id else ChatAttachment.objects.none()

    def perform_create(self, serializer):
        message_id = self.request.data.get('message_id')
        message = get_object_or_404(ChatMessage, pk=message_id)
        serializer.save(message=message)
