import django_filters
from .models import Delivery, DeliveryTracking


class DeliveryFilter(django_filters.FilterSet):
    status = django_filters.ChoiceFilter(field_name='status')
    rider = django_filters.NumberFilter(field_name='rider_id')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')
    payment_status = django_filters.CharFilter(field_name='payment_status')

    class Meta:
        model = Delivery
        fields = ['status', 'rider', 'from_date', 'to_date', 'payment_status']