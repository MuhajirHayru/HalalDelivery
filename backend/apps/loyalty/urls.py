from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LoyaltyProgramViewSet, LoyaltyPointViewSet, LoyaltyRewardViewSet

router = DefaultRouter()
router.register(r'programs', LoyaltyProgramViewSet, basename='loyalty-program')
router.register(r'points', LoyaltyPointViewSet, basename='loyalty-point')
router.register(r'rewards', LoyaltyRewardViewSet, basename='loyalty-reward')

urlpatterns = [
    path('', include(router.urls)),
]
