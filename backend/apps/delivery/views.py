from django.conf import settings
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Delivery, DeliveryTracking, DeliveryProof, DeliverySLA, DeliveryStatus
from .serializers import DeliverySerializer, DeliveryTrackingSerializer, DeliveryProofSerializer
from .services import assign_rider_to_delivery, handle_rider_rejection
from ..users.permissions import IsRiderProfileOwner


class DeliveryViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DeliverySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'DELIVERY_RIDER':
            return Delivery.objects.filter(rider=user, is_deleted=False)
        elif user.role == 'CUSTOMER':
            return Delivery.objects.filter(order__customer=user, is_deleted=False)
        elif user.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF'):
            return Delivery.objects.filter(order__restaurant__owner=user, is_deleted=False)
        elif user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Delivery.objects.filter(is_deleted=False)
        return Delivery.objects.none()

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def assign(self, request, pk=None):
        delivery = self.get_object()
        rider_id = request.data.get('rider_id')
        delivery.rider_id = rider_id
        delivery.status = DeliveryStatus.ASSIGNED
        delivery.assigned_at = timezone.now()
        delivery.save()
        return Response({'message': 'Rider assigned'})


class DeliveryProofViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryProofSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        delivery_id = self.request.query_params.get('delivery_id')
        return DeliveryProof.objects.filter(delivery_id=delivery_id) if delivery_id else DeliveryProof.objects.none()

    def perform_create(self, serializer):
        delivery_id = self.request.data.get('delivery_id')
        delivery = Delivery.objects.get(pk=delivery_id)
        delivery.status = DeliveryStatus.DELIVERED
        delivery.delivered_at = timezone.now()
        delivery.save()
        serializer.save(delivery=delivery)


class RiderDeliveryViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsRiderProfileOwner]

    def list(self, request):
        deliveries = Delivery.objects.filter(rider=request.user).order_by('-created_at')
        serializer = DeliverySerializer(deliveries, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        delivery = get_object_or_404(Delivery, pk=pk, rider=request.user)
        delivery.status = DeliveryStatus.ACCEPTED
        delivery.accepted_at = timezone.now()
        delivery.save()
        return Response({'message': 'Delivery accepted'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        delivery = get_object_or_404(Delivery, pk=pk, rider=request.user)
        handle_rider_rejection(delivery, request.user.rider_profile)
        return Response({'message': 'Delivery rejected, reassigning...'})