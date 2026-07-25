from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsAdminOrSuperAdmin

from .models import Page, PageSection
from .serializers import PageSerializer, PageSectionSerializer


class PageViewSet(viewsets.ModelViewSet):
    serializer_class = PageSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = Page.objects.all().order_by('title')


class PageSectionViewSet(viewsets.ModelViewSet):
    serializer_class = PageSectionSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = PageSection.objects.all().order_by('page', 'sort_order')
