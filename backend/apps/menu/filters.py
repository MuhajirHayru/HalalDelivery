import django_filters
from .models import Food, MenuCategory, Meal, Combo, SpecialOffer


class FoodFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name='category_id')
    restaurant = django_filters.NumberFilter(field_name='restaurant_id')
    status = django_filters.CharFilter(field_name='status')
    is_featured = django_filters.BooleanFilter(field_name='is_featured')
    is_halal = django_filters.BooleanFilter(field_name='is_halal')
    is_vegetarian = django_filters.BooleanFilter(field_name='is_vegetarian')
    is_vegan = django_filters.BooleanFilter(field_name='is_vegan')
    min_price = django_filters.NumberFilter(field_name='base_price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='base_price', lookup_expr='lte')
    search = django_filters.CharFilter(field_name='name', lookup_expr='icontains')

    class Meta:
        model = Food
        fields = ['category', 'restaurant', 'status', 'is_featured', 'is_halal', 'is_vegetarian', 'is_vegan']


class MenuCategoryFilter(django_filters.FilterSet):
    restaurant = django_filters.NumberFilter(field_name='restaurant_id')
    is_active = django_filters.BooleanFilter(field_name='is_active')

    class Meta:
        model = MenuCategory
        fields = ['restaurant', 'is_active']


class SpecialOfferFilter(django_filters.FilterSet):
    restaurant = django_filters.NumberFilter(field_name='restaurant_id')
    is_active = django_filters.BooleanFilter(field_name='is_active')

    class Meta:
        model = SpecialOffer
        fields = ['restaurant', 'is_active']