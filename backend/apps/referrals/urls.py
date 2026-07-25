from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReferralViewSet, ReferralRewardViewSet

router = DefaultRouter()
router.register(r'', ReferralViewSet, basename='referral')
router.register(r'rewards', ReferralRewardViewSet, basename='referral-reward')

urlpatterns = [
    path('', include(router.urls)),
]
