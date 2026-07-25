import django_filters
from .models import Review


class ReviewFilter(django_filters.FilterSet):
    restaurant = django_filters.NumberFilter(field_name='restaurant_id')
    user = django_filters.NumberFilter(field_name='user_id')
    rating = django_filters.NumberFilter(field_name='rating', lookup_expr='gte')
    is_verified = django_filters.BooleanFilter(field_name='is_verified_purchase')
    from_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    to_date = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Review
        fields = ['restaurant', 'user', 'rating', 'is_verified']
