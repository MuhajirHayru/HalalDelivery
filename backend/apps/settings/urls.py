from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PlatformSettingsViewSet, TaxRateViewSet, DeliveryZoneConfigViewSet

router = DefaultRouter()
router.register(r'platform', PlatformSettingsViewSet, basename='platform-settings')
router.register(r'tax-rates', TaxRateViewSet, basename='tax-rate')
router.register(r'delivery-zones', DeliveryZoneConfigViewSet, basename='delivery-zone')

urlpatterns = [
    path('', include(router.urls)),
]
