import django_filters
from .models import AnalyticsEvent, DailyAnalytics


class AnalyticsFilter(django_filters.FilterSet):
    event_type = django_filters.ChoiceFilter(field_name='event_type')
    user = django_filters.NumberFilter(field_name='user_id')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = AnalyticsEvent
        fields = ['event_type', 'user']
