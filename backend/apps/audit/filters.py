import django_filters
from .models import AuditLog


class AuditLogFilter(django_filters.FilterSet):
    actor = django_filters.NumberFilter(field_name='actor_id')
    action = django_filters.ChoiceFilter(field_name='action')
    content_type = django_filters.CharFilter(field_name='content_type', lookup_expr='iexact')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = AuditLog
        fields = ['actor', 'action', 'content_type']
