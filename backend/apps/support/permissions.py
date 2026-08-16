from rest_framework import permissions


class IsSupportAgentOrAdmin(permissions.BasePermission):
    """Support agents and platform admins can manage all tickets/FAQs."""

    def has_permission(self, request, view):
        return getattr(request.user, 'role', None) in ('SUPPORT_AGENT', 'ADMIN', 'SUPER_ADMIN')
