import django_filters
from .models import SupportTicket, FAQ


class SupportTicketFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(field_name='status')
    priority = django_filters.ChoiceFilter(field_name='priority')
    assignee = django_filters.NumberFilter(field_name='assignee_id')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = SupportTicket
        fields = ['status', 'priority', 'assignee']


class FAQFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name='category', lookup_expr='iexact')
    is_published = django_filters.BooleanFilter(field_name='is_published')

    class Meta:
        model = FAQ
        fields = ['category', 'is_published']
