from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsAdminOrSuperAdmin

from .models import PlatformSettings, TaxRate, DeliveryZoneConfig
from .serializers import PlatformSettingsSerializer, TaxRateSerializer, DeliveryZoneConfigSerializer


class PlatformSettingsViewSet(viewsets.ModelViewSet):
    serializer_class = PlatformSettingsSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = PlatformSettings.objects.all().order_by('key')


class TaxRateViewSet(viewsets.ModelViewSet):
    serializer_class = TaxRateSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = TaxRate.objects.all().order_by('country', 'name')


class DeliveryZoneConfigViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryZoneConfigSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = DeliveryZoneConfig.objects.all().order_by('zone')
