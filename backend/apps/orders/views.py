from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .models import Order, OrderItem, OrderStatusHistory, CartItem, OrderStatus
from .serializers import OrderSerializer, OrderCreateSerializer, OrderItemSerializer, CartItemSerializer
from ..accounts.permissions import IsOwnerOrAdmin
from ..restaurants.permissions import IsRestaurantAdmin
from ..restaurants.services import restaurants_for_user
from ..delivery.models import Delivery, DeliveryStatus
from ..delivery.services import assign_rider_to_delivery
from ..delivery.serializers import DeliveryTrackingSerializer
from ..locations import maps

RESTAURANT_MANAGED_STATUSES = {
    OrderStatus.CONFIRMED,
    OrderStatus.PREPARING,
    OrderStatus.READY_FOR_PICKUP,
    OrderStatus.CANCELLED,
}


def apply_order_status_transition(order, new_status, user):
    """Validate and persist an order status transition with timestamps."""
    current = order.status
    if new_status == current:
        return True

    if new_status == OrderStatus.CANCELLED:
        if current not in (OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PREPARING):
            raise ValueError('Order cannot be cancelled from its current state')
        order.is_cancelled = True
        order.cancelled_at = timezone.now()
    elif new_status == OrderStatus.CONFIRMED:
        if current != OrderStatus.PENDING:
            raise ValueError('Order can only be confirmed while pending')
        order.accepted_at = timezone.now()
    elif new_status == OrderStatus.PREPARING:
        if current not in (OrderStatus.CONFIRMED, OrderStatus.PENDING):
            raise ValueError('Order can only start preparing after confirmation')
        order.preparing_at = timezone.now()
    elif new_status == OrderStatus.READY_FOR_PICKUP:
        if current not in (OrderStatus.PREPARING, OrderStatus.CONFIRMED):
            raise ValueError('Order must be preparing before ready for pickup')
        order.ready_at = timezone.now()
    else:
        raise ValueError(f'Status {new_status} cannot be set through this endpoint')

    order.status = new_status
    order.save(update_fields=['status', 'is_cancelled', 'cancelled_at', 'accepted_at',
                              'preparing_at', 'ready_at', 'updated_at'])
    OrderStatusHistory.objects.create(order=order, status=new_status, updated_by=user)

    from ..notifications.services import notify_user
    status_messages = {
        OrderStatus.CONFIRMED: 'Your order has been confirmed by the restaurant.',
        OrderStatus.PREPARING: 'The restaurant is preparing your order.',
        OrderStatus.READY_FOR_PICKUP: 'Your order is ready for pickup.',
        OrderStatus.CANCELLED: 'Your order has been cancelled.',
    }
    if new_status in status_messages:
        notify_user(
            order.customer,
            'ORDER_STATUS',
            f'Order #{order.order_number} {order.get_status_display()}',
            status_messages[new_status],
            data={'order_id': str(order.id), 'status': order.status},
        )
    if new_status == OrderStatus.CANCELLED:
        notify_user(
            order.restaurant.owner,
            'ORDER_STATUS',
            f'Order #{order.order_number} Cancelled',
            f'Order #{order.order_number} was cancelled.',
            data={'order_id': str(order.id), 'status': order.status},
        )
    return True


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
            return Order.objects.filter(restaurant__in=restaurants_for_user(user), is_deleted=False).order_by('-created_at')
        elif user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Order.objects.filter(is_deleted=False).order_by('-created_at')
        return Order.objects.none()

    def perform_create(self, serializer):
        order = serializer.save()
        OrderStatusHistory.objects.create(order=order, status=OrderStatus.PENDING)
        delivery = Delivery.objects.create(order=order)

        restaurant = order.restaurant
        delivery.pickup_location = {
            'latitude': restaurant.latitude,
            'longitude': restaurant.longitude,
            'address': restaurant.street or restaurant.city or restaurant.name,
            'name': restaurant.name,
        }
        dropoff = dict(order.delivery_location or {})
        if not dropoff.get('latitude') and order.address_id:
            dropoff['latitude'] = order.address.latitude
            dropoff['longitude'] = order.address.longitude
            if not dropoff.get('address'):
                dropoff['address'] = getattr(order.address, 'address_text', '') or getattr(order.address, 'street', '')
        delivery.dropoff_location = dropoff
        delivery.earned_amount = order.delivery_fee
        delivery.estimated_duration_minutes = restaurant.estimated_prep_time
        try:
            import math
            pickup = delivery.pickup_location or {}
            if (pickup.get('latitude') is not None and dropoff.get('latitude') is not None
                    and pickup.get('longitude') is not None and dropoff.get('longitude') is not None):
                p1, p2 = math.radians(float(pickup['latitude'])), math.radians(float(dropoff['latitude']))
                dp = math.radians(float(dropoff['latitude']) - float(pickup['latitude']))
                dl = math.radians(float(dropoff['longitude']) - float(pickup['longitude']))
                a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
                delivery.distance_km = round(2 * 6371.0 * math.asin(math.sqrt(a)), 2)
        except (ValueError, TypeError):
            pass
        delivery.save(update_fields=['pickup_location', 'dropoff_location', 'earned_amount',
                                     'estimated_duration_minutes', 'distance_km', 'updated_at'])

        from ..notifications.services import notify_user
        notify_user(
            order.customer,
            'ORDER_STATUS',
            f'Order #{order.order_number} Placed',
            'Your order has been placed successfully.',
            data={'order_id': str(order.id), 'status': order.status},
        )
        try:
            assign_rider_to_delivery(delivery)
            try:
                owner = order.restaurant.owner
                notify_user(
                    owner,
                    'ORDER_STATUS',
                    f'New Order #{order.order_number}',
                    f'Order from {order.customer.full_name or order.customer.email}',
                    data={'order_id': str(order.id)},
                )
            except Exception:
                pass
        except Exception:
            try:
                notify_user(
                    order.customer,
                    'ORDER_STATUS',
                    f'Order #{order.order_number} Status Update',
                    'We are looking for a rider. Please wait.',
                    data={'order_id': str(order.id), 'status': 'pending_rider'},
                )
            except Exception:
                pass

    def update(self, request, *args, **kwargs):
        user = request.user
        if user.role not in ('SUPER_ADMIN', 'ADMIN', 'RESTAURANT_OWNER', 'RESTAURANT_STAFF'):
            return Response(
                {'error': 'Customers cannot modify orders. Use the cancel action instead.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        order = self.get_object()
        new_status = request.data.get('status')
        if new_status and new_status != order.status:
            if user.role in ('SUPER_ADMIN', 'ADMIN'):
                allowed = set(RESTAURANT_MANAGED_STATUSES) | {OrderStatus.CANCELLED}
            else:
                allowed = RESTAURANT_MANAGED_STATUSES
            if new_status not in allowed:
                return Response(
                    {'error': f'Status {new_status} cannot be set by a restaurant'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            try:
                apply_order_status_transition(order, new_status, user)
            except ValueError as exc:
                return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
            return Response(OrderSerializer(order, context=self.get_serializer_context()).data)

        serializer = self.get_serializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        if request.user.role not in ('SUPER_ADMIN', 'ADMIN'):
            return Response({'error': 'Orders cannot be deleted'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if not order.can_cancel:
            return Response({'error': 'Order cannot be cancelled'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = OrderStatus.CANCELLED
        order.is_cancelled = True
        order.cancelled_at = timezone.now()
        order.cancellation_reason = request.data.get('reason', '')
        order.save(update_fields=['status', 'is_cancelled', 'cancelled_at', 'cancellation_reason', 'updated_at'])
        OrderStatusHistory.objects.create(order=order, status=OrderStatus.CANCELLED, updated_by=request.user)

        from ..notifications.services import notify_user
        notify_user(
            order.restaurant.owner,
            'ORDER_STATUS',
            f'Order #{order.order_number} Cancelled',
            f'Order #{order.order_number} was cancelled by the customer.',
            data={'order_id': str(order.id), 'status': order.status},
        )
        return Response({'message': 'Order cancelled successfully'})

    @action(detail=True, methods=['post'])
    def reorder(self, request, pk=None):
        from ..menu.models import Size
        order = self.get_object()
        for item in order.items.all():
            size = None
            if item.size:
                size = Size.objects.filter(food=item.food, name__iexact=item.size).first()
            CartItem.objects.get_or_create(
                customer=request.user,
                restaurant=order.restaurant,
                food=item.food,
                defaults={'quantity': item.quantity, 'size': size, 'notes': item.notes},
            )
        return Response({'message': 'Items added to cart'})

    @action(detail=True, methods=['get'])
    def tracking(self, request, pk=None):
        order = self.get_object()
        delivery = Delivery.objects.filter(order=order).first()
        if not delivery:
            return Response({'tracking': [], 'route': [], 'status': order.status})
        tracking = delivery.tracking_points.all()
        serializer = DeliveryTrackingSerializer(tracking, many=True)
        dropoff = delivery.dropoff_location or {}
        data = {
            'tracking': serializer.data,
            'route': [],
            'status': order.status,
            'delivery_status': delivery.status,
            'dropoff_latitude': dropoff.get('latitude'),
            'dropoff_longitude': dropoff.get('longitude'),
        }
        order_data = OrderSerializer(order, context=self.get_serializer_context()).data
        for field in ('rider_latitude', 'rider_longitude', 'restaurant_latitude', 'restaurant_longitude',
                      'rider_location_updated_at', 'rider_location_is_stale',
                      'estimated_arrival', 'distance_remaining'):
            data[field] = order_data.get(field)
        if (
            delivery.status in (DeliveryStatus.PICKED_UP, DeliveryStatus.ON_THE_WAY, DeliveryStatus.ARRIVED)
            and not data['rider_location_is_stale']
            and data['rider_latitude'] is not None
            and data['rider_longitude'] is not None
            and data['dropoff_latitude'] is not None
            and data['dropoff_longitude'] is not None
        ):
            route = maps.directions(
                f"{data['rider_latitude']},{data['rider_longitude']}",
                f"{data['dropoff_latitude']},{data['dropoff_longitude']}",
            )
            if route:
                data['route'] = route['coordinates']
                # The routed distance/time is more accurate than the straight-line estimate.
                if route.get('distance_meters') and route.get('duration_seconds'):
                    data['distance_remaining'] = f"{route['distance_meters'] / 1000:.1f} km"
                    data['estimated_arrival'] = (
                        timezone.now() + timedelta(seconds=route['duration_seconds'])
                    ).isoformat()
                data['route_source'] = route.get('source')
        return Response(data)


class RestaurantOrderViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsRestaurantAdmin]

    def list(self, request):
        orders = Order.objects.filter(
            restaurant__in=restaurants_for_user(request.user)
        ).order_by('-created_at')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        order = get_object_or_404(
            Order.objects.filter(restaurant__in=restaurants_for_user(request.user)), pk=pk
        )
        if order.status != OrderStatus.PENDING:
            return Response({'error': 'Order can only be accepted while pending'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            apply_order_status_transition(order, OrderStatus.CONFIRMED, request.user)
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'message': 'Order accepted'})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        order = get_object_or_404(
            Order.objects.filter(restaurant__in=restaurants_for_user(request.user)), pk=pk
        )
        if order.status not in (OrderStatus.PENDING, OrderStatus.CONFIRMED):
            return Response({'error': 'Order can only be rejected while pending or confirmed'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = OrderStatus.CANCELLED
        order.is_cancelled = True
        order.cancellation_reason = request.data.get('reason', '')
        order.cancelled_at = timezone.now()
        order.save(update_fields=['status', 'is_cancelled', 'cancellation_reason', 'cancelled_at', 'updated_at'])
        OrderStatusHistory.objects.create(order=order, status=OrderStatus.CANCELLED, updated_by=request.user)

        from ..notifications.services import notify_user
        notify_user(
            order.customer,
            'ORDER_STATUS',
            f'Order #{order.order_number} Cancelled',
            f'Your order from {order.restaurant.name} was cancelled by the restaurant.',
            data={'order_id': str(order.id), 'status': order.status},
        )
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
        food = serializer.validated_data['food']
        restaurant = serializer.validated_data.get('restaurant') or food.restaurant
        if restaurant.id != food.restaurant_id:
            return Response(
                {'error': 'Food does not belong to the selected restaurant'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        CartItem.objects.get_or_create(
            customer=request.user,
            food=food,
            restaurant=restaurant,
            defaults={'quantity': serializer.validated_data.get('quantity', 1), 'size': serializer.validated_data.get('size'), 'notes': serializer.validated_data.get('notes', '')},
        )
        return Response({'message': 'Added to cart'}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def save_for_later(self, request, pk=None):
        item = CartItem.objects.get(pk=pk, customer=request.user)
        item.is_saved = True
        item.save()
        return Response({'message': 'Saved for later'})
