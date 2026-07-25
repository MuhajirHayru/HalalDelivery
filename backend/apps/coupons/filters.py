import django_filters
from .models import Coupon


class CouponFilter(django_filters.FilterSet):
    code = django_filters.CharFilter(field_name='code', lookup_expr='iexact')
    restaurant = django_filters.NumberFilter(field_name='restaurant_id')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    valid_from = django_filters.DateTimeFilter(field_name='valid_from', lookup_expr='gte')
    valid_to = django_filters.DateTimeFilter(field_name='valid_to', lookup_expr='lte')

    class Meta:
        model = Coupon
        fields = ['code', 'restaurant', 'is_active', 'valid_from', 'valid_to']
