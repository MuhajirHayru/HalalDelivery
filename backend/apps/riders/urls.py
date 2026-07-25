from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VehicleViewSet, RiderProfileViewSet, RiderLocationViewSet, RiderVerificationViewSet, RiderEarningViewSet, rider_stats

router = DefaultRouter()
router.register(r'vehicles', VehicleViewSet, basename='vehicle')
router.register(r'profile', RiderProfileViewSet, basename='rider-profile')
router.register(r'locations', RiderLocationViewSet, basename='rider-location')
router.register(r'verifications', RiderVerificationViewSet, basename='rider-verification')
router.register(r'earnings', RiderEarningViewSet, basename='rider-earning')

urlpatterns = [
    path('', include(router.urls)),
    path('stats/', rider_stats, name='rider-stats'),
]