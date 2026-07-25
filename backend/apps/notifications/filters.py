import django_filters
from .models import Notification


class NotificationFilter(django_filters.FilterSet):
    is_read = django_filters.BooleanFilter(field_name='is_read')
    channel = django_filters.ChoiceFilter(field_name='channel')
    notification_type = django_filters.ChoiceFilter(field_name='notification_type')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Notification
        fields = ['is_read', 'channel', 'notification_type']
