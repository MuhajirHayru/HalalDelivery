import django_filters
from .models import Order


class OrderFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(field_name='status')
    payment_status = django_filters.ChoiceFilter(field_name='payment_status')
    restaurant = django_filters.NumberFilter(field_name='restaurant_id')
    customer = django_filters.NumberFilter(field_name='customer_id')
    min_total = django_filters.NumberFilter(field_name='total', lookup_expr='gte')
    max_total = django_filters.NumberFilter(field_name='total', lookup_expr='lte')
    from_date = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Order
        fields = ['status', 'payment_status', 'restaurant', 'customer']