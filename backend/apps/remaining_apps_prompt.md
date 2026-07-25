This is a HalalFoodDelivery Platform Django backend project at C:\Users\pc\Desktop\HalalDelivery\backend.
Existing Django apps already built with models, serializers, views, urls:
- apps/users (User model with roles: SUPER_ADMIN, ADMIN, RESTAURANT_OWNER, RESTAURANT_STAFF, DELIVERY_RIDER, CUSTOMER, GUEST)
- apps/authentication (OTP, PasswordResetToken, TwoFactorSession models)
- apps/locations (Country, State, City, Zone, Neighborhood, Address with PointField for GIS)
- apps/restaurants (Restaurant model with ratings, halal, locations)
- apps/menu (MenuCategory, Food, FoodImage, FoodVideo, Size, Addon, AddonCategory, Meal, Combo, SpecialOffer)
- apps/orders (Order, OrderItem, OrderStatusHistory, OrderRating, CartItem)
- apps/riders (RiderProfile, Vehicle, RiderLocation, RiderVerification, RiderEarning)
- apps/delivery (Delivery, DeliveryTracking, DeliveryProof, DeliverySLA)

Now you need to build the following remaining apps. Each app must have standard Django REST Framework structure.

For each app, create ALL of these files:
1. __init__.py (empty file)
2. apps.py (AppConfig)
3. models.py (all models with proper fields, Meta, __str__)
4. serializers.py (DRF serializers)
5. views.py (viewsets or APIViews)
6. urls.py (routers or path patterns)
7. filters.py (django-filter classes)
8. permissions.py (DRF permission classes)
9. signals.py (post_save, pre_save receivers)
10. admin.py (ModelAdmin classes)
11. tasks.py (Celery tasks where applicable)

Apps to build:
1. apps/payments
2. apps/wallets
3. apps/reviews
4. apps/coupons
5. apps/referrals
6. apps/loyalty
7. apps/notifications
8. apps/chat
9. apps/cms
10. apps/content
11. apps/analytics
12. apps/settings
13. apps/sessions
14. apps/support
15. apps/audit

Key requirements:
- Use Django 5+, DRF, GeoDjango patterns from existing apps as reference
- Each app should have comprehensive models with all necessary fields
- Use REST framework best practices (viewsets where possible, filter_backends, pagination)
- Include proper permissions, filters, and validation
- Admin classes should be clean and functional
- All templates/folders should already exist under backend/
- Base project settings already configured in backend/config/settings/base.py
- URL patterns use path('api/v1/...') pattern
- Use settings.AUTH_USER_MODEL for user references
- Use timezone.now() for datetime fields
- Use proper choices and enums
- Include comprehensive comments in English only
- No emojis in code
- Use clean, production-quality code