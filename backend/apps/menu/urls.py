from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MenuCategoryViewSet, FoodViewSet, FoodImageViewSet, SizeViewSet,
    AddonViewSet, AddonCategoryViewSet, MealViewSet, ComboViewSet,
    SpecialOfferViewSet, PublicMenuCategoriesView, PublicMenuFoodsView,
)

router = DefaultRouter()
router.register(r'categories', MenuCategoryViewSet, basename='menu-category')
router.register(r'foods', FoodViewSet, basename='food')
router.register(r'food-images', FoodImageViewSet, basename='food-image')
router.register(r'sizes', SizeViewSet, basename='size')
router.register(r'addons', AddonViewSet, basename='addon')
router.register(r'addon-categories', AddonCategoryViewSet, basename='addon-category')
router.register(r'meals', MealViewSet, basename='meal')
router.register(r'combos', ComboViewSet, basename='combo')
router.register(r'special-offers', SpecialOfferViewSet, basename='special-offer')

urlpatterns = [
    path('public/categories/', PublicMenuCategoriesView.as_view(), name='public-categories'),
    path('public/foods/', PublicMenuFoodsView.as_view(), name='public-foods'),
    path('', include(router.urls)),
]