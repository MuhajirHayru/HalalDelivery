import django_filters
from .models import RiderProfile, RiderLocation


class RiderProfileFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(field_name='status')
    is_available = django_filters.BooleanFilter(field_name='is_available')
    is_verified = django_filters.BooleanFilter(field_name='is_verified')

    class Meta:
        model = RiderProfile
        fields = ['status', 'is_available', 'is_verified']


class RiderLocationFilter(django_filters.FilterSet):
    rider = django_filters.NumberFilter(field_name='rider_id')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = RiderLocation
        fields = ['rider', 'from_date', 'to_date']