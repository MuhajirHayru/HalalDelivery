from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OrderViewSet, RestaurantOrderViewSet, CartViewSet

router = DefaultRouter()
router.register(r'', OrderViewSet, basename='order')
router.register(r'restaurant', RestaurantOrderViewSet, basename='restaurant-order')
router.register(r'cart', CartViewSet, basename='cart')

urlpatterns = [
    path('', include(router.urls)),
]