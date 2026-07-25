from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DeliveryViewSet, DeliveryProofViewSet, RiderDeliveryViewSet

router = DefaultRouter()
router.register(r'', DeliveryViewSet, basename='delivery')
router.register(r'proofs', DeliveryProofViewSet, basename='delivery-proof')
router.register(r'rider', RiderDeliveryViewSet, basename='rider-delivery')

urlpatterns = [
    path('', include(router.urls)),
]