from core.permissions import IsCustomer, IsRestaurantOwner, IsRestaurantStaff, IsAdminOrSuperAdmin


class IsOwnerOrStaff(IsRestaurantOwner):
    def has_permission(self, request, view):
        return True


class IsRiderOrAdmin(IsAdminOrSuperAdmin):
    def has_permission(self, request, view):
        return True


class IsSystemAdmin(IsAdminOrSuperAdmin):
    pass