from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ConversationViewSet, ChatMessageViewSet, ChatAttachmentViewSet

router = DefaultRouter()
router.register(r'conversations', ConversationViewSet, basename='conversation')
router.register(r'messages', ChatMessageViewSet, basename='chat-message')
router.register(r'attachments', ChatAttachmentViewSet, basename='chat-attachment')

urlpatterns = [
    path('', include(router.urls)),
]
