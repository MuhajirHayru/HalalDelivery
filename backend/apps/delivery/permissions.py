from rest_framework import permissions


class CanManageDelivery(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'DELIVERY_RIDER', 'CUSTOMER')

    def has_object_permission(self, request, view, obj):
        if request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        if request.user.role == 'DELIVERY_RIDER':
            return obj.rider == request.user
        if request.user.role == 'CUSTOMER':
            return obj.order.customer == request.user
        return False


class IsDeliveryRider(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'DELIVERY_RIDER'