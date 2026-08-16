"""Public (customer-facing) menu payload helpers.

These payloads are consumed by the web frontend and the Flutter customer app.
They deliberately expose only what a shopper needs to see and order — including
size and add-on options so clients can build a valid order request — while the
authoritative price calculation always stays on the backend.
"""

from .models import Addon, Size


def public_food_payload(food):
    """Build the public representation of a single food item."""
    primary_image = (
        food.images.filter(is_primary=True).first()
        if hasattr(food, 'images')
        else None
    )
    sizes = Size.objects.filter(food=food, is_active=True).order_by('sort_order')
    addons = Addon.objects.filter(
        restaurant_id=food.restaurant_id, is_active=True
    ).order_by('sort_order')

    return {
        'id': food.id,
        'name': food.name,
        'slug': food.slug,
        'short_description': food.short_description,
        'full_description': food.full_description,
        'base_price': str(food.base_price),
        'discount_price': str(food.discount_price) if food.discount_price else None,
        'effective_price': str(food.effective_price),
        'category': {'id': food.category.id, 'name': food.category.name} if food.category else None,
        'image': primary_image.image.url if primary_image and primary_image.image else None,
        'is_halal': food.is_halal,
        'is_vegetarian': food.is_vegetarian,
        'is_vegan': food.is_vegan,
        'is_spicy': food.is_spicy,
        'spice_level': food.spice_level,
        'prep_time_minutes': food.prep_time_minutes,
        'calories': food.calories,
        'status': food.status,
        'is_featured': food.is_featured,
        'max_order_quantity': food.max_order_quantity,
        'tags': food.tags if hasattr(food, 'tags') and food.tags else [],
        'sizes': [
            {
                'id': size.id,
                'name': size.name,
                'description': size.description,
                'price_adjustment': str(size.price_adjustment),
                'unit': size.unit,
                'is_default': size.is_default,
            }
            for size in sizes
        ],
        'addons': [
            {
                'id': addon.id,
                'name': addon.name,
                'description': addon.description,
                'price': str(addon.price),
            }
            for addon in addons
        ],
    }
