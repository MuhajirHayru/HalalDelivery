import django_filters
from core.base import HAS_GEODJANGO
from .models import Restaurant

try:
    from django.contrib.gis.db.models.functions import Distance
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import D
except Exception:
    Distance = None
    Point = None
    D = None


class RestaurantFilter(django_filters.FilterSet):
    city = django_filters.NumberFilter(field_name='city_id')
    cuisine = django_filters.CharFilter(field_name='cuisine_types', lookup_expr='icontains')
    rating = django_filters.NumberFilter(field_name='rating', lookup_expr='gte')
    verified = django_filters.BooleanFilter(field_name='is_verified')
    open_now = django_filters.BooleanFilter(field_name='is_open_now')
    halal = django_filters.BooleanFilter(field_name='halal_certified')
    search = django_filters.CharFilter(method='filter_search')
    near_location = django_filters.CharFilter(method='filter_near_location')
    radius_km = django_filters.NumberFilter(method='filter_radius', default=5)

    class Meta:
        model = Restaurant
        fields = ['city', 'cuisine', 'rating', 'verified', 'open_now', 'halal']

    def filter_search(self, queryset, name, value):
        return queryset.filter(name__icontains=value)

    def filter_near_location(self, queryset, name, value):
        if not HAS_GEODJANGO:
            return queryset
        try:
            lat, lng = map(float, value.split(','))
            radius = float(self.data.get('radius_km', 5))
            point = Point(lng, lat, srid=4326)
            return queryset.filter(location__distance_lte=(point, D(km=radius))).annotate(distance=Distance('location', point)).order_by('distance')
        except (ValueError, TypeError):
            return queryset

    def filter_radius(self, queryset, name, value):
        return queryset