from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RestaurantViewSet, RestaurantOwnerViewSet, AdminRestaurantViewSet, restaurant_dashboard_stats

router = DefaultRouter()
router.register(r'', RestaurantViewSet, basename='restaurant')
router.register(r'owner/restaurants', RestaurantOwnerViewSet, basename='owner-restaurant')
router.register(r'admin/restaurants', AdminRestaurantViewSet, basename='admin-restaurant')

urlpatterns = [
    path('dashboard/stats/', restaurant_dashboard_stats, name='restaurant-dashboard-stats'),
    path('', include(router.urls)),
]
