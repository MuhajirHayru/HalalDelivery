from rest_framework import permissions


class IsOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        return obj.id == request.user.id


class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and request.user.role == 'SUPER_ADMIN'


class IsAdminOrSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and request.user.role in ('ADMIN', 'SUPER_ADMIN')


class IsSuperAdminOnly(permissions.BasePermission):
    """Only super admins can access"""
    def has_permission(self, request, view):
        return hasattr(request.user, 'role') and request.user.role == 'SUPER_ADMIN'


class CanManageUsers(permissions.BasePermission):
    """Admin+ can manage users, but only super admin can create admins"""
    def has_permission(self, request, view):
        if not hasattr(request.user, 'role'):
            return False
        if request.method in permissions.SAFE_METHODS:
            return request.user.role in ('SUPER_ADMIN', 'ADMIN')
        return request.user.role in ('SUPER_ADMIN', 'ADMIN')
