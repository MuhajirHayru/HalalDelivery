from rest_framework import permissions


class CanManageMenuItem(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF')

    def has_object_permission(self, request, view, obj):
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        if hasattr(obj, 'restaurant'):
            return obj.restaurant.owner == request.user
        return False