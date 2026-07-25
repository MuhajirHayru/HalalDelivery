import django_filters
from .models import TaxRate, DeliveryZoneConfig


class TaxRateFilter(django_filters.FilterSet):
    country = django_filters.CharFilter(field_name='country', lookup_expr='iexact')
    is_active = django_filters.BooleanFilter(field_name='is_active')

    class Meta:
        model = TaxRate
        fields = ['country', 'is_active']


class DeliveryZoneConfigFilter(django_filters.FilterSet):
    zone = django_filters.NumberFilter(field_name='zone_id')
    is_active = django_filters.BooleanFilter(field_name='is_active')

    class Meta:
        model = DeliveryZoneConfig
        fields = ['zone', 'is_active']
