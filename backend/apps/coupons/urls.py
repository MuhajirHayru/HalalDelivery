from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CouponViewSet, CouponUsageViewSet

router = DefaultRouter()
router.register(r'', CouponViewSet, basename='coupon')
router.register(r'usages', CouponUsageViewSet, basename='coupon-usage')

urlpatterns = [
    path('', include(router.urls)),
]
