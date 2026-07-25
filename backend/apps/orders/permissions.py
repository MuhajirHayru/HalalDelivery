from rest_framework import permissions


class IsOrderOwner(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN', 'CUSTOMER', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF')

    def has_object_permission(self, request, view, obj):
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        if request.user.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF'):
            return obj.restaurant.owner == request.user or obj.restaurant.staff.filter(user=request.user).exists()
        return obj.customer == request.user


class CanManageOrders(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF', 'DELIVERY_RIDER')