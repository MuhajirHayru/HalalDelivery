import django_filters
from decimal import Decimal
from .models import PaymentTransaction, PaymentRefund, SavedPaymentMethod


class PaymentTransactionFilter(django_filters.FilterSet):
    payment_method = django_filters.ChoiceFilter(field_name='payment_method')
    status = django_filters.ChoiceFilter(field_name='status')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    min_amount = django_filters.NumberFilter(field_name='amount', lookup_expr='gte')
    max_amount = django_filters.NumberFilter(field_name='amount', lookup_expr='lte')

    class Meta:
        model = PaymentTransaction
        fields = ['payment_method', 'status', 'from_date', 'to_date', 'min_amount', 'max_amount']


class PaymentRefundFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(field_name='status')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = PaymentRefund
        fields = ['status', 'from_date', 'to_date']


class SavedPaymentMethodFilter(django_filters.FilterSet):
    method_type = django_filters.ChoiceFilter(field_name='method_type')
    is_default = django_filters.BooleanFilter(field_name='is_default')

    class Meta:
        model = SavedPaymentMethod
        fields = ['method_type', 'is_default']
