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
from .permissions import IsDeliveryRider
from ..accounts.models import User
from ..restaurants.services import restaurants_for_user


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
            return Delivery.objects.filter(order__restaurant__in=restaurants_for_user(user), is_deleted=False)
        elif user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Delivery.objects.filter(is_deleted=False)
        return Delivery.objects.none()

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        user = request.user
        if user.role not in ('SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF'):
            return Response({'error': 'You do not have permission to assign riders'}, status=status.HTTP_403_FORBIDDEN)
        delivery = self.get_object()
        rider_id = request.data.get('rider_id')
        if not rider_id:
            return Response({'error': 'rider_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        rider = get_object_or_404(User, pk=rider_id)
        if rider.role != 'DELIVERY_RIDER':
            return Response({'error': 'Target user is not a delivery rider'}, status=status.HTTP_400_BAD_REQUEST)
        delivery.rider_id = rider_id
        delivery.status = DeliveryStatus.ASSIGNED
        delivery.assigned_at = timezone.now()
        delivery.save()
        return Response({'message': 'Rider assigned'})


class DeliveryProofViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryProofSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        delivery_id = self.request.query_params.get('delivery_id')
        qs = DeliveryProof.objects.all()
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            qs = qs
        elif user.role == 'DELIVERY_RIDER':
            qs = qs.filter(delivery__rider=user)
        elif user.role == 'CUSTOMER':
            qs = qs.filter(delivery__order__customer=user)
        elif user.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF'):
            qs = qs.filter(delivery__order__restaurant__in=restaurants_for_user(user))
        else:
            qs = qs.none()
        if delivery_id:
            qs = qs.filter(delivery_id=delivery_id)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        delivery_id = self.request.data.get('delivery_id')
        delivery = get_object_or_404(Delivery, pk=delivery_id)
        allowed = user.role in ('SUPER_ADMIN', 'ADMIN') or delivery.rider_id == user.id
        if not allowed:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Only the assigned rider can submit delivery proof')
        if user.role == 'DELIVERY_RIDER' and delivery.rider_id != user.id:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('You are not assigned to this delivery')
        if delivery.status not in (DeliveryStatus.DELIVERED,):
            delivery.status = DeliveryStatus.DELIVERED
            delivery.delivered_at = timezone.now()
            delivery.save()
            from apps.orders.models import Order, OrderStatusHistory, OrderStatus
            order = delivery.order
            if order.status != OrderStatus.DELIVERED:
                order.status = OrderStatus.DELIVERED
                order.delivered_at = timezone.now()
                order.save()
                OrderStatusHistory.objects.create(order=order, status=OrderStatus.DELIVERED, updated_by=user)
        serializer.save(delivery=delivery)


class RiderDeliveryViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsDeliveryRider]

    def list(self, request):
        deliveries = Delivery.objects.filter(rider=request.user).order_by('-created_at')
        serializer = DeliverySerializer(deliveries, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        delivery = get_object_or_404(Delivery, pk=pk, rider=request.user)
        if delivery.status != DeliveryStatus.ASSIGNED:
            return Response({'error': 'Delivery is not in an assignable state'}, status=status.HTTP_400_BAD_REQUEST)
        delivery.status = DeliveryStatus.ACCEPTED
        delivery.accepted_at = timezone.now()
        delivery.save()
        return Response({'message': 'Delivery accepted'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        delivery = get_object_or_404(Delivery, pk=pk, rider=request.user)
        if delivery.status != DeliveryStatus.ASSIGNED:
            return Response({'error': 'Delivery is not in an assignable state'}, status=status.HTTP_400_BAD_REQUEST)
        handle_rider_rejection(delivery, request.user.rider_profile)
        return Response({'message': 'Delivery rejected, reassigning...'})