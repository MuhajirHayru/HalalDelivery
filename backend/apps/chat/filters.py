import django_filters
from .models import Conversation


class ConversationFilter(django_filters.FilterSet):
    participants = django_filters.NumberFilter(field_name='participants__id')
    is_active = django_filters.BooleanFilter(field_name='is_active')

    class Meta:
        model = Conversation
        fields = ['participants', 'is_active']
