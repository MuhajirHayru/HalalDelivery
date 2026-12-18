"""
Main URL configuration for HalalDelivery platform.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)
from config.health import health

admin.site.site_header = 'HalalDelivery Administration'
admin.site.site_title = 'HalalDelivery Admin'
admin.site.index_title = 'Platform Management'

urlpatterns = [
    # Liveness check for the hosting platform, at its default path and a named one.
    path('', health, name='health'),
    path('health/', health),
    path('admin/', admin.site.urls),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # Core
    path('api/v1/accounts/', include('apps.accounts.urls')),
    path('api/v1/restaurants/', include('apps.restaurants.urls')),
    path('api/v1/menu/', include('apps.menu.urls')),
    path('api/v1/orders/', include('apps.orders.urls')),
    path('api/v1/delivery/', include('apps.delivery.urls')),
    path('api/v1/payments/', include('apps.payments.urls')),
    path('api/v1/reviews/', include('apps.reviews.urls')),
    path('api/v1/coupons/', include('apps.coupons.urls')),
    path('api/v1/wallets/', include('apps.wallets.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/chat/', include('apps.chat.urls')),
    path('api/v1/analytics/', include('apps.analytics.urls')),
    path('api/v1/cms/', include('apps.cms.urls')),
    path('api/v1/support/', include('apps.support.urls')),
    path('api/v1/riders/', include('apps.delivery.rider_urls')),
    path('api/v1/favorites/', include('apps.restaurants.favorites_urls')),
    path('api/v1/locations/', include('apps.locations.urls')),
    # Stub endpoints (frontend expects these, full impl TBD)
    path('api/v1/', include('apps.stubs.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    try:
        import debug_toolbar
        urlpatterns.append(path('__debug__/', include(debug_toolbar.urls)))
    except ImportError:
        pass
