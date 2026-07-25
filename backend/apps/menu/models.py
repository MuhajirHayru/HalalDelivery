from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class MenuCategory(models.Model):
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='menu_categories')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='menu/categories/', blank=True, null=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'menu_categories'
        ordering = ['sort_order', 'name']
        unique_together = ('restaurant', 'name')

    def __str__(self):
        return f'{self.restaurant.name} - {self.name}'


class Food(models.Model):
    STATUS_CHOICES = (
        ('AVAILABLE', 'Available'),
        ('OUT_OF_STOCK', 'Out of Stock'),
        ('DISCONTINUED', 'Discontinued'),
        ('SEASONAL', 'Seasonal'),
    )
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='foods')
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name='foods')
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255)
    short_description = models.CharField(max_length=500, blank=True)
    full_description = models.TextField(blank=True)
    ingredients = models.TextField(blank=True, help_text='Comma-separated ingredients')
    allergens = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    is_featured = models.BooleanField(default=False)
    is_halal = models.BooleanField(default=True)
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)
    is_spicy = models.BooleanField(default=False)
    spice_level = models.PositiveSmallIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    prep_time_minutes = models.PositiveIntegerField(default=30)
    serving_size = models.CharField(max_length=50, blank=True)
    stock = models.PositiveIntegerField(default=0)
    max_order_quantity = models.PositiveIntegerField(default=99)
    base_price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    discount_start = models.DateTimeField(blank=True, null=True)
    discount_end = models.DateTimeField(blank=True, null=True)
    calories = models.PositiveIntegerField(blank=True, null=True)
    protein = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    carbs = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    fat = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    fiber = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    sodium = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    preparation_steps = models.JSONField(default=list, blank=True)
    tags = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'menu_foods'
        ordering = ['-is_featured', '-created_at']
        unique_together = ('restaurant', 'slug')

    def __str__(self):
        return self.name

    @property
    def effective_price(self):
        if self.discount_price and self.discount_start and self.discount_end:
            now = timezone.now()
            if self.discount_start <= now <= self.discount_end:
                return self.discount_price
        return self.base_price

    @property
    def discount_percentage(self):
        if self.discount_price and self.base_price:
            return round((self.base_price - self.discount_price) / self.base_price * 100, 0)
        return 0


class FoodImage(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='menu/foods/')
    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'menu_food_images'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.food.name} - Image'


class FoodVideo(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name='videos')
    video = models.FileField(upload_to='menu/food_videos/')
    thumbnail = models.ImageField(upload_to='menu/food_video_thumbs/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'menu_food_videos'


class Size(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name='sizes')
    name = models.CharField(max_length=50)
    description = models.CharField(max_length=255, blank=True)
    price_adjustment = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    unit = models.CharField(max_length=50, blank=True, help_text='e.g., ml, oz, g, inch, ft²')
    sort_order = models.PositiveIntegerField(default=0)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'menu_sizes'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.food.name} - {self.name}'


class Addon(models.Model):
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='addons')
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    image = models.ImageField(upload_to='menu/addons/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'menu_addons'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.restaurant.name} - {self.name}'


class AddonCategory(models.Model):
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='addon_categories')
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True)
    min_select = models.PositiveIntegerField(default=0)
    max_select = models.PositiveIntegerField(default=99)
    is_required = models.BooleanField(default=False)
    addons = models.ManyToManyField(Addon, related_name='categories')
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'menu_addon_categories'
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.restaurant.name} - {self.name}'


class Ingredient(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name='ingredients_detailed')
    name = models.CharField(max_length=100)
    quantity = models.CharField(max_length=50, blank=True)
    is_allergen = models.BooleanField(default=False)

    class Meta:
        db_table = 'menu_ingredients'


class Nutrition(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name='nutrition')
    calories = models.PositiveIntegerField(blank=True, null=True)
    protein = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    carbs = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    fat = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    fiber = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    sodium = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    sugar = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    cholesterol = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    serving_size = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'menu_nutrition'


class Meal(models.Model):
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='meals')
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name='meals')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    foods = models.ManyToManyField(Food, related_name='in_meals')
    sizes = models.ManyToManyField(Size, related_name='in_meals', blank=True)
    addons = models.ManyToManyField(Addon, related_name='in_meals', blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    image = models.ImageField(upload_to='menu/meals/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    calories = models.PositiveIntegerField(blank=True, null=True)
    prep_time_minutes = models.PositiveIntegerField(default=30)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'menu_meals'
        ordering = ['sort_order']

    def __str__(self):
        return self.name


class Combo(models.Model):
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='combos')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    foods = models.ManyToManyField(Food, related_name='in_combos')
    sizes = models.ManyToManyField(Size, related_name='in_combos', blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    discount_price = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    image = models.ImageField(upload_to='menu/combos/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    prep_time_minutes = models.PositiveIntegerField(default=30)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'menu_combos'
        ordering = ['sort_order']


class SpecialOffer(models.Model):
    OFFER_TYPE_CHOICES = (
        ('PERCENTAGE', 'Percentage Discount'),
        ('FIXED', 'Fixed Amount Discount'),
        ('FREE_DELIVERY', 'Free Delivery'),
        ('BOGO', 'Buy One Get One'),
    )
    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.CASCADE, related_name='special_offers')
    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name='special_offers', null=True, blank=True)
    meal = models.ForeignKey(Meal, on_delete=models.CASCADE, related_name='special_offers', null=True, blank=True)
    combo = models.ForeignKey(Combo, on_delete=models.CASCADE, related_name='special_offers', null=True, blank=True)
    offer_type = models.CharField(max_length=20, choices=OFFER_TYPE_CHOICES)
    discount_value = models.DecimalField(max_digits=8, decimal_places=2)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    banner_image = models.ImageField(upload_to='menu/offers/', blank=True, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    min_order_amount = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    max_usage = models.PositiveIntegerField(blank=True, null=True)
    usage_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'menu_special_offers'


class FoodReviewable(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE, related_name='reviewables')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'menu_food_reviewable'
        unique_together = ('food',)