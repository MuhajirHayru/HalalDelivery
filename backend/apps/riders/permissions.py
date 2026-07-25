from rest_framework import permissions


class IsRider(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role == 'DELIVERY_RIDER'


class IsRiderProfileOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.rider == request.user


class IsRiderAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ('SUPER_ADMIN', 'ADMIN')