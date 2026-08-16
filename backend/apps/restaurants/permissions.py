from rest_framework import permissions

from .services import is_restaurant_admin


class IsRestaurantAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return getattr(request.user, 'role', None) in (
            'SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF'
        )

    def has_object_permission(self, request, view, obj):
        return is_restaurant_admin(request.user, obj)


class CanManageMenu(permissions.BasePermission):
    def has_permission(self, request, view):
        return getattr(request.user, 'role', None) in (
            'SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF'
        )

    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        restaurant = getattr(obj, 'restaurant', None)
        if restaurant is None:
            return False
        return is_restaurant_admin(request.user, restaurant)
