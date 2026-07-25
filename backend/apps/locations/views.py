from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from .models import Country, State, City, Zone, Neighborhood, Address
from .serializers import CountrySerializer, StateSerializer, CitySerializer, ZoneSerializer, NeighborhoodSerializer, AddressSerializer


class CountryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Country.objects.filter(is_active=True)
    serializer_class = CountrySerializer
    permission_classes = [AllowAny]
    pagination_class = None


class StateViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = StateSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        country_id = self.request.query_params.get('country_id')
        return State.objects.filter(country_id=country_id, is_active=True) if country_id else State.objects.filter(is_active=True)


class CityViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CitySerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        state_id = self.request.query_params.get('state_id')
        return City.objects.filter(state_id=state_id, is_active=True, delivery_enabled=True) if state_id else City.objects.filter(is_active=True, delivery_enabled=True)


class ZoneViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ZoneSerializer
    permission_classes = [AllowAny]
    pagination_class = None

    def get_queryset(self):
        city_id = self.request.query_params.get('city_id')
        return Zone.objects.filter(city_id=city_id, is_active=True) if city_id else Zone.objects.filter(is_active=True)


class NeighborhoodViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NeighborhoodSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        city_id = self.request.query_params.get('city_id')
        return Neighborhood.objects.filter(city_id=city_id, is_active=True) if city_id else Neighborhood.objects.filter(is_active=True)


class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user, is_deleted=False).order_by('-is_default', '-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['patch'])
    def set_default(self, request, pk=None):
        address = self.get_object()
        Address.objects.filter(user=request.user).update(is_default=False)
        address.is_default = True
        address.save()
        return Response({'message': 'Default address updated'})