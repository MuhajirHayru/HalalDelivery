from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RestaurantViewSet, RestaurantOwnerViewSet

router = DefaultRouter()
router.register(r'', RestaurantViewSet, basename='restaurant')
router.register(r'owner/restaurants', RestaurantOwnerViewSet, basename='owner-restaurant')

urlpatterns = [
    path('', include(router.urls)),
]