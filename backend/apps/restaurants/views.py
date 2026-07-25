from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from core.base import HAS_GEODJANGO

try:
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import D
except Exception:
    Point = None
    D = None

from .models import Restaurant
from ..locations.models import City
from .serializers import RestaurantSerializer, RestaurantCreateSerializer, RestaurantOwnerSerializer
from ..users.permissions import IsRestaurantOwnerPermission


import math


def _safe_float(value, default=None):
    """Parse float from user input, rejecting NaN and Infinity."""
    try:
        result = float(value)
        if math.isnan(result) or math.isinf(result):
            return default
        return result
    except (TypeError, ValueError):
        return default


class RestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RestaurantSerializer
    permission_classes = [AllowAny]
    filterset_class = None

    def get_queryset(self):
        queryset = Restaurant.objects.filter(status='APPROVED', is_deleted=False, accepts_orders=True)
        city_id = self.request.query_params.get('city_id')
        lat = self.request.query_params.get('lat')
        lng = self.request.query_params.get('lng')
        radius = _safe_float(self.request.query_params.get('radius', 10), default=10)
        cuisine = self.request.query_params.get('cuisine')
        rating = self.request.query_params.get('rating')
        verified = self.request.query_params.get('verified')
        if city_id:
            queryset = queryset.filter(city_id=city_id)
        if HAS_GEODJANGO and lat and lng and Point is not None:
            lat_f = _safe_float(lat)
            lng_f = _safe_float(lng)
            if lat_f is None or lng_f is None:
                return queryset.none()
            user_location = Point(lng_f, lat_f, srid=4326)
            queryset = queryset.filter(location__distance_lte=(user_location, D(km=radius)))
        if cuisine:
            queryset = queryset.filter(cuisine_types__icontains=cuisine)
        if rating:
            rating_f = _safe_float(rating)
            if rating_f is not None:
                queryset = queryset.filter(rating__gte=rating_f)
        if verified == 'true':
            queryset = queryset.filter(is_verified=True)
        return queryset


class RestaurantOwnerViewSet(viewsets.ModelViewSet):
    serializer_class = RestaurantOwnerSerializer
    permission_classes = [IsAuthenticated, IsRestaurantOwnerPermission]

    def get_queryset(self):
        return Restaurant.objects.filter(owner=self.request.user, is_deleted=False)

    def get_serializer_class(self):
        if self.action == 'list':
            return RestaurantOwnerSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return RestaurantCreateSerializer
        return RestaurantSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['patch'])
    def toggle_open(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.is_open_now = not restaurant.is_open_now
        restaurant.save()
        return Response({'is_open_now': restaurant.is_open_now})