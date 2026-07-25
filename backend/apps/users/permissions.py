from rest_framework import permissions


class IsOwnerOrAdmin(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff or request.user.role in ('SUPER_ADMIN', 'ADMIN'):
            return True
        return obj.id == request.user.id


class IsRestaurantOwnerPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'RESTAURANT_OWNER'

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class IsRiderPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'DELIVERY_RIDER'


class IsCustomerPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'CUSTOMER'


class IsRider(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'DELIVERY_RIDER'


class IsRiderProfileOwner(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'DELIVERY_RIDER'

    def has_object_permission(self, request, view, obj):
        return obj.rider == request.user
