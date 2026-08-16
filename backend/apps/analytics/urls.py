from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AnalyticsEventViewSet, DailyAnalyticsViewSet, RestaurantAnalyticsViewSet, RiderAnalyticsViewSet, admin_dashboard_stats
from .platform_config import PlatformConfigView, PlatformConfigUpdateView

router = DefaultRouter()
router.register(r'events', AnalyticsEventViewSet, basename='analytics-event')
router.register(r'daily', DailyAnalyticsViewSet, basename='daily-analytics')
router.register(r'restaurants', RestaurantAnalyticsViewSet, basename='restaurant-analytics')
router.register(r'riders', RiderAnalyticsViewSet, basename='rider-analytics')

urlpatterns = [
    path('', include(router.urls)),
    path('admin/dashboard/stats/', admin_dashboard_stats, name='admin-dashboard-stats'),
    path('platform/config/', PlatformConfigView.as_view(), name='platform-config'),
    path('platform/config/update/', PlatformConfigUpdateView.as_view(), name='platform-config-update'),
]