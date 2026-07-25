from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BannerViewSet, SliderViewSet, PromoBannerViewSet

router = DefaultRouter()
router.register(r'banners', BannerViewSet, basename='banner')
router.register(r'sliders', SliderViewSet, basename='slider')
router.register(r'promos', PromoBannerViewSet, basename='promo-banner')

urlpatterns = [
    path('', include(router.urls)),
]
