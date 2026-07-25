import django_filters
from .models import User


class UserFilter(django_filters.FilterSet):
    role = django_filters.ChoiceFilter(field_name='role')
    status = django_filters.ChoiceFilter(field_name='status')
    is_verified = django_filters.BooleanFilter(field_name='is_verified')
    email = django_filters.CharFilter(field_name='email', lookup_expr='icontains')
    phone = django_filters.CharFilter(field_name='phone', lookup_expr='icontains')

    class Meta:
        model = User
        fields = ['role', 'status', 'is_verified']