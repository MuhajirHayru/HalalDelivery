from rest_framework import permissions


class IsLoyaltyOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        return obj.user == request.user


class CanManageLoyalty(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER')
