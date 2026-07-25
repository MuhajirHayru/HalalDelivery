import django_filters
from .models import Banner, Slider, PromoBanner


class ContentFilter(django_filters.FilterSet):
    is_active = django_filters.BooleanFilter(field_name='is_active')
    position = django_filters.CharFilter(field_name='position')

    class Meta:
        model = Banner
        fields = ['is_active', 'position']
