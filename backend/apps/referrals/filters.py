import django_filters
from .models import Referral


class ReferralFilter(django_filters.FilterSet):
    referrer = django_filters.NumberFilter(field_name='referrer_id')
    is_used = django_filters.BooleanFilter(field_name='is_used')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Referral
        fields = ['referrer', 'is_used']
