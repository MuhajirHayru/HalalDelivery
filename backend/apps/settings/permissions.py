from rest_framework import permissions


class CanManageSettings(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN')
