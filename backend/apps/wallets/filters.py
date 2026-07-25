import django_filters
from .models import WalletTransaction


class WalletTransactionFilter(django_filters.FilterSet):
    transaction_type = django_filters.ChoiceFilter(field_name='transaction_type')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = WalletTransaction
        fields = ['transaction_type', 'from_date', 'to_date']
