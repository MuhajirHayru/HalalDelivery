from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsAdminOrSuperAdmin

from .models import Banner, Slider, PromoBanner
from .serializers import BannerSerializer, SliderSerializer, PromoBannerSerializer


class BannerViewSet(viewsets.ModelViewSet):
    serializer_class = BannerSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = Banner.objects.all().order_by('sort_order', '-created_at')


class SliderViewSet(viewsets.ModelViewSet):
    serializer_class = SliderSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = Slider.objects.all().order_by('sort_order', '-created_at')


class PromoBannerViewSet(viewsets.ModelViewSet):
    serializer_class = PromoBannerSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = PromoBanner.objects.all().order_by('sort_order', '-created_at')
