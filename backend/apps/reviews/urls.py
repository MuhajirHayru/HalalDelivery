from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ReviewViewSet, ReviewImageViewSet, ReviewReplyViewSet

router = DefaultRouter()
router.register(r'', ReviewViewSet, basename='review')
router.register(r'images', ReviewImageViewSet, basename='review-image')
router.register(r'replies', ReviewReplyViewSet, basename='review-reply')

urlpatterns = [
    path('', include(router.urls)),
]
