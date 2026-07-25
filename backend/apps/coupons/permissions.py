from rest_framework import permissions


class IsCouponOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        return obj.restaurant.owner == request.user


class CanManageCoupons(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF')
