from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.utils import timezone
from .models import Order, OrderItem, OrderStatusHistory, CartItem, OrderStatus as OrderStatusEnum
from .serializers import OrderSerializer, OrderCreateSerializer, OrderItemSerializer, CartItemSerializer
from ..users.permissions import IsOwnerOrAdmin
from ..restaurants.permissions import IsRestaurantAdmin
from ..delivery.models import Delivery, DeliveryStatus
from ..delivery.services import assign_rider_to_delivery
from ..notifications.models import Notification


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'CUSTOMER':
            return Order.objects.filter(customer=user, is_deleted=False).order_by('-created_at')
        elif user.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF'):
            return Order.objects.filter(restaurant__owner=user, is_deleted=False).order_by('-created_at')
        elif user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Order.objects.filter(is_deleted=False).order_by('-created_at')
        return Order.objects.none()

    def perform_create(self, serializer):
        order = serializer.save()
        OrderStatusHistory.objects.create(order=order, status=OrderStatusEnum.PENDING)
        delivery = Delivery.objects.create(order=order)
        try:
            assign_rider_to_delivery(delivery)
            Notification.objects.create(
                user=order.restaurant.owner,
                notification_type='NEW_ORDER',
                title=f'New Order #{order.order_number}',
                message=f'Order from {order.customer.get_full_name()}',
                data={'order_id': str(order.id)},
                channel='PUSH',
            )
        except Exception as e:
            Notification.objects.create(
                user=order.customer,
                notification_type='ORDER_STATUS',
                title=f'Order #{order.order_number} Status Update',
                message='We are looking for a rider. Please wait.',
                data={'order_id': str(order.id), 'status': 'pending_rider'},
                channel='PUSH',
            )

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if not order.can_cancel:
            return Response({'error': 'Order cannot be cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = OrderStatus.CANCELLED
        order.cancelled_at = timezone.now()
        order.cancellation_reason = request.data.get('reason', '')
        order.save()
        OrderStatusHistory.objects.create(order=order, status=OrderStatus.CANCELLED)
        return Response({'message': 'Order cancelled successfully'})

    @action(detail=True, methods=['post'])
    def reorder(self, request, pk=None):
        order = self.get_object()
        for item in order.items.all():
            CartItem.objects.get_or_create(
                customer=request.user,
                restaurant=order.restaurant,
                food=item.food,
                defaults={'quantity': item.quantity, 'size_id': item.size, 'notes': item.notes},
            )
        return Response({'message': 'Items added to cart'})


class RestaurantOrderViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsRestaurantAdmin]

    def list(self, request):
        orders = Order.objects.filter(restaurant__owner=request.user).order_by('-created_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        order = get_object_or_404(Order, pk=pk, restaurant__owner=request.user)
        order.status = OrderStatus.CONFIRMED
        order.accepted_at = timezone.now()
        order.save()
        OrderStatusHistory.objects.create(order=order, status=OrderStatus.CONFIRMED)
        return Response({'message': 'Order accepted'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        order = get_object_or_404(Order, pk=pk, restaurant__owner=request.user)
        order.status = OrderStatus.CANCELLED
        order.cancellation_reason = request.data.get('reason', '')
        order.cancelled_at = timezone.now()
        order.save()
        return Response({'message': 'Order rejected'})


class CartViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        items = CartItem.objects.filter(customer=request.user, is_deleted=False, is_saved=False)
        serializer = CartItemSerializer(items, many=True)
        return Response(serializer.data)

    def create(self, request):
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        CartItem.objects.get_or_create(
            customer=request.user,
            food=serializer.validated_data['food'],
            restaurant=serializer.validated_data['restaurant'],
            defaults={'quantity': serializer.validated_data.get('quantity', 1), 'size': serializer.validated_data.get('size'), 'notes': serializer.validated_data.get('notes', '')},
        )
        return Response({'message': 'Added to cart'}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def save_for_later(self, request, pk=None):
        item = CartItem.objects.get(pk=pk, customer=request.user)
        item.is_saved = True
        item.save()
        return Response({'message': 'Saved for later'})