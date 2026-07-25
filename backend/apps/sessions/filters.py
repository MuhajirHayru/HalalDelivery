import django_filters
from .models import Session


class SessionFilter(django_filters.FilterSet):
    user = django_filters.NumberFilter(field_name='user_id')
    is_active = django_filters.BooleanFilter(field_name='is_active')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Session
        fields = ['user', 'is_active']
