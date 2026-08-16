import re
from rest_framework import serializers
from .models import MenuCategory, Food, FoodImage, FoodVideo, Size, Addon, AddonCategory, Ingredient, Nutrition, Meal, Combo, SpecialOffer


class FoodImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodImage
        fields = ('id', 'food', 'image', 'is_primary', 'sort_order')


class FoodVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodVideo
        fields = ('id', 'food', 'video', 'thumbnail')


class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ('id', 'food', 'name', 'description', 'price_adjustment', 'unit', 'sort_order', 'is_default', 'is_active')


class AddonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Addon
        fields = ('id', 'restaurant', 'name', 'description', 'price', 'image', 'is_active', 'sort_order')


class AddonCategorySerializer(serializers.ModelSerializer):
    addons = AddonSerializer(many=True, read_only=True)
    addon_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model = AddonCategory
        fields = ('id', 'restaurant', 'name', 'description', 'min_select', 'max_select',
                  'is_required', 'addons', 'addon_ids', 'sort_order', 'is_active')
        read_only_fields = ('id',)

    def create(self, validated_data):
        addon_ids = validated_data.pop('addon_ids', [])
        category = super().create(validated_data)
        category.addons.set(addon_ids)
        return category


class MenuCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuCategory
        fields = ('id', 'restaurant', 'name', 'description', 'image', 'sort_order', 'is_active')
        read_only_fields = ('id',)


class CategoryNestedField(serializers.PrimaryKeyRelatedField):
    def to_representation(self, value):
        pk = value if isinstance(value, int) else value.pk
        try:
            obj = MenuCategory.objects.only('name').get(pk=pk)
            return {'id': obj.pk, 'name': obj.name}
        except MenuCategory.DoesNotExist:
            return None

class FoodSerializer(serializers.ModelSerializer):
    images = FoodImageSerializer(many=True, read_only=True)
    sizes = SizeSerializer(many=True, read_only=True)
    effective_price = serializers.ReadOnlyField()
    category = CategoryNestedField(queryset=MenuCategory.objects.all())

    class Meta:
        model = Food
        fields = ('id', 'restaurant', 'category', 'name', 'slug', 'short_description', 'full_description',
                  'ingredients', 'allergens', 'status', 'is_featured', 'is_halal', 'is_vegetarian',
                  'is_vegan', 'is_gluten_free', 'is_spicy', 'spice_level', 'prep_time_minutes',
                  'serving_size', 'stock', 'max_order_quantity', 'base_price', 'discount_price',
                  'discount_start', 'discount_end', 'calories', 'protein', 'carbs', 'fat',
                  'fiber', 'sodium', 'preparation_steps', 'tags', 'metadata',
                  'images', 'sizes', 'effective_price', 'created_at', 'updated_at')
        read_only_fields = ('id', 'effective_price', 'created_at', 'updated_at')

    def create(self, validated_data):
        if not validated_data.get('slug') and validated_data.get('name'):
            validated_data['slug'] = re.sub(r'[^a-z0-9]+', '-', validated_data['name'].lower())[:255]
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if not validated_data.get('slug') and validated_data.get('name'):
            validated_data['slug'] = re.sub(r'[^a-z0-9]+', '-', validated_data['name'].lower())[:255]
        return super().update(instance, validated_data)


class MealSerializer(serializers.ModelSerializer):
    foods = FoodSerializer(many=True, read_only=True)
    food_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model = Meal
        fields = ('id', 'restaurant', 'category', 'name', 'description', 'foods', 'food_ids',
                  'sizes', 'addons', 'price', 'discount_price', 'image', 'is_active', 'is_featured',
                  'calories', 'prep_time_minutes', 'sort_order', 'created_at')


class ComboSerializer(serializers.ModelSerializer):
    class Meta:
        model = Combo
        fields = ('id', 'restaurant', 'name', 'description', 'foods', 'sizes', 'price',
                  'discount_price', 'image', 'is_active', 'is_featured', 'prep_time_minutes', 'sort_order')


class SpecialOfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecialOffer
        fields = ('id', 'restaurant', 'food', 'meal', 'combo', 'offer_type', 'discount_value',
                  'title', 'description', 'banner_image', 'start_date', 'end_date',
                  'min_order_amount', 'max_usage', 'usage_count', 'is_active', 'created_at')