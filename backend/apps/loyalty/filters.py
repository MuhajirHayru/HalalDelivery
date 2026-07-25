import django_filters
from .models import LoyaltyPoint


class LoyaltyFilter(django_filters.FilterSet):
    user = django_filters.NumberFilter(field_name='user_id')
    program = django_filters.NumberFilter(field_name='program_id')
    transaction_type = django_filters.ChoiceFilter(field_name='transaction_type')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = LoyaltyPoint
        fields = ['user', 'program', 'transaction_type']
