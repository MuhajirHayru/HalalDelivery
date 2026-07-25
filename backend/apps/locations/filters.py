import django_filters
from django.contrib.gis.geos import Point
from core.base import HAS_GEODJANGO
from .models import Country, State, City, Zone, Neighborhood, Address


class CountryFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    code = django_filters.CharFilter(field_name='code', lookup_expr='iexact')

    class Meta:
        model = Country
        fields = ['name', 'code']


class StateFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    country = django_filters.NumberFilter(field_name='country_id')

    class Meta:
        model = State
        fields = ['country']


class CityFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(field_name='name', lookup_expr='icontains')
    state = django_filters.NumberFilter(field_name='state_id')
    delivery_enabled = django_filters.BooleanFilter(field_name='delivery_enabled')

    class Meta:
        model = City
        fields = ['state', 'delivery_enabled']


class AddressFilter(django_filters.FilterSet):
    address_type = django_filters.CharFilter(field_name='address_type')
    is_default = django_filters.BooleanFilter(field_name='is_default')
    city = django_filters.NumberFilter(field_name='city_id')
    near_location = django_filters.CharFilter(method='filter_near_location')
    radius_km = django_filters.NumberFilter(method='filter_radius', default=10)

    class Meta:
        model = Address
        fields = ['address_type', 'is_default', 'city', 'near_location', 'radius_km']

    def filter_near_location(self, queryset, name, value):
        if not HAS_GEODJANGO:
            return queryset
        try:
            lat, lng = map(float, value.split(','))
            point = Point(lng, lat, srid=4326)
            return queryset.filter(location__distance_lte=(point, self.radius_km * 1000))
        except (ValueError, TypeError):
            return queryset

    def filter_radius(self, queryset, name, value):
        return queryset