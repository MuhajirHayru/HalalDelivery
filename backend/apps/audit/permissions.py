from rest_framework import permissions


class CanViewAudit(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN')
