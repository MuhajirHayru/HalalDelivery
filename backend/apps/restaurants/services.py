"""Tenant helpers for restaurants. A user "belongs to" a restaurant when they
own it or are an active staff member. Admin roles are platform-wide and are
not restricted to a specific restaurant.
"""
from django.db.models import Q

from .models import Restaurant


def restaurants_for_user(user):
    """Return the queryset of restaurants the given user can manage.

    Owners see their own restaurants, staff members see every restaurant
    they have an active membership in. Platform admins (ADMIN/SUPER_ADMIN)
    have platform-wide visibility.
    """
    if not user or not getattr(user, 'is_authenticated', False):
        return Restaurant.objects.none()
    if user.role in ('SUPER_ADMIN', 'ADMIN'):
        return Restaurant.objects.filter(is_deleted=False)
    if user.role == 'RESTAURANT_OWNER':
        return Restaurant.objects.filter(owner=user)
    if user.role == 'RESTAURANT_STAFF':
        return Restaurant.objects.filter(
            Q(staff_member__user=user) & Q(staff_member__is_active=True)
        ).distinct()
    return Restaurant.objects.none()


def is_restaurant_admin(user, restaurant):
    """Object-level check: platform admin, restaurant owner, or active staff."""
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    if user.role in ('SUPER_ADMIN', 'ADMIN'):
        return True
    if user.role == 'RESTAURANT_OWNER':
        return restaurant.owner_id == user.id
    if user.role == 'RESTAURANT_STAFF':
        return restaurant.staff.filter(user=user, is_active=True).exists()
    return False
