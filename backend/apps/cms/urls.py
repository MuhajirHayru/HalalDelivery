from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PageViewSet, PageSectionViewSet

router = DefaultRouter()
router.register(r'pages', PageViewSet, basename='page')
router.register(r'sections', PageSectionViewSet, basename='page-section')

urlpatterns = [
    path('', include(router.urls)),
]
