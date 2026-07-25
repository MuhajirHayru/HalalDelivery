from rest_framework import permissions


class IsConversationParticipant(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        if hasattr(obj, 'participants'):
            return obj.participants.filter(id=request.user.id).exists()
        if hasattr(obj, 'conversation'):
            return obj.conversation.participants.filter(id=request.user.id).exists()
        if hasattr(obj, 'message'):
            return obj.message.conversation.participants.filter(id=request.user.id).exists()
        return False
