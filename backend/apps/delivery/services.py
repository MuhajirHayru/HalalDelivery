from core.base import HAS_GEODJANGO
from django.db.models import Q, F, ExpressionWrapper, FloatField
from django.utils import timezone
from decimal import Decimal
import logging
import time

try:
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import D
except Exception:
    Point = None
    D = None

from apps.accounts.models import RiderProfile
from apps.orders.models import Order, OrderStatusHistory, OrderStatus
from apps.delivery.models import Delivery, DeliveryStatus
from apps.notifications.models import Notification
from core.exceptions import RiderNotAvailableError

logger = logging.getLogger(__name__)


def find_nearest_available_rider(order):
    """
    Find the best available rider for an order using weighted scoring.
    Criteria: verified, online, available, within radius, GPS distance, rating, fewest active deliveries, fastest ETA.
    """
    restaurant = order.restaurant
    search_radius = getattr(order, '_rider_search_radius', 10.0)

    eligible_riders = RiderProfile.objects.filter(
        is_available=True,
        is_verified=True,
        status='online',
    ).select_related('user')

    riders_with_location = []
    for rider in eligible_riders:
        loc = rider.current_location or {}
        try:
            lat = float(loc.get('latitude', 0) or 0)
            lng = float(loc.get('longitude', 0) or 0)
            if lat == 0 and lng == 0:
                continue
            if HAS_GEODJANGO and restaurant.location:
                r_point = Point(restaurant.location.x, restaurant.location.y, srid=4326)
                rider_point = Point(lng, lat, srid=4326)
                distance_km = r_point.distance(rider_point) * 100
            else:
                distance_km = ((restaurant.longitude or 0) - lng) ** 2 + ((restaurant.latitude or 0) - lat) ** 2
                distance_km = distance_km ** 0.5 * 111
            if distance_km <= search_radius:
                riders_with_location.append((rider, distance_km))
        except (ValueError, TypeError, AttributeError):
            continue

    if not riders_with_location:
        raise RiderNotAvailableError(f'No riders available within {search_radius}km')

    scored = []
    for rider, distance_km in riders_with_location:
        active_deliveries = Delivery.objects.filter(
            rider=rider.user,
            status__in=[
                DeliveryStatus.ASSIGNED,
                DeliveryStatus.ACCEPTED,
                DeliveryStatus.PICKING_UP,
                DeliveryStatus.PICKED_UP,
                DeliveryStatus.ON_THE_WAY,
            ],
        ).count()

        score = Decimal('0')
        score += Decimal('40') * Decimal(str(1 - min(distance_km / search_radius, 1)))
        score += Decimal('25') * (rider.rating_avg / Decimal('5.0'))
        score += Decimal('20') * Decimal(str(1 - min(active_deliveries / 3, 1)))
        score += Decimal('15') * (1 if rider.vehicle_type else 0)

        scored.append((rider, score, distance_km, active_deliveries))

    scored.sort(key=lambda x: (-x[1], x[2], x[3]))
    best_rider = scored[0][0]
    return best_rider, scored[0][1]


def assign_rider_to_delivery(delivery):
    """
    Attempt to assign a rider to a delivery with retry logic.
    """
    for attempt in range(3):
        try:
            rider, score = find_nearest_available_rider(delivery.order)
            delivery.rider = rider.user
            delivery.status = DeliveryStatus.ASSIGNED
            delivery.assigned_at = timezone.now()
            delivery.metadata['assignment_score'] = str(score)
            delivery.metadata['assignment_attempt'] = attempt + 1
            delivery.save()

            if hasattr(rider, 'status'):
                rider.status = 'on_delivery'
                rider.is_available = False
                rider.save()

            send_rider_assignment_notification(rider.user, delivery)

            OrderStatusHistory.objects.create(
                order=delivery.order,
                status=OrderStatus.ASSIGNED,
                notes=f'Assigned to rider {rider.user.full_name or rider.user.email}',
                updated_by=rider.user,
            )

            logger.info(f'Assigned rider {rider.user.id} to delivery {delivery.id}')
            return rider
        except RiderNotAvailableError:
            if attempt < 2:
                time.sleep(10)
                continue
            raise

    raise RiderNotAvailableError('Could not assign rider after retries')


def send_rider_assignment_notification(rider_user, delivery):
    order = delivery.order
    Notification.objects.create(
        user=rider_user,
        notification_type='DELIVERY_REQUEST',
        title=f'New Delivery Request #{order.order_number}',
        body=f'Pickup from {order.restaurant.name}',
        data={
            'delivery_id': str(delivery.id),
            'order_id': str(order.id),
            'restaurant_name': order.restaurant.name,
            'restaurant_address': order.restaurant.street,
            'estimated_earnings': str(delivery.earned_amount),
            'distance_km': str(delivery.distance_km) if delivery.distance_km else '0',
        },
        channel='PUSH',
    )


def handle_rider_rejection(delivery, rider):
    delivery.status = DeliveryStatus.PENDING
    delivery.rider = None
    delivery.assigned_at = None
    delivery.save()

    if hasattr(rider, 'status'):
        rider.status = 'online'
        rider.is_available = True
        rider.save()

    try:
        assign_rider_to_delivery(delivery)
    except RiderNotAvailableError:
        Notification.objects.create(
            user=delivery.order.customer,
            notification_type='DELIVERY_DELAYED',
            title='Delivery Update',
            body='We are searching for a new rider. Please stay tuned.',
            data={'order_id': str(delivery.order.id)},
            channel='PUSH',
        )


RIDER_ASSIGNMENT_TIMEOUT_SECONDS = 60 * 3


def expire_stale_assignments():
    """Reassign deliveries whose rider never accepted within the timeout window.

    Expired assignments are reset to PENDING (rider freed up) and a new rider is
    assigned. Runs at most one reassignment attempt to avoid hot loops.
    """
    from datetime import timedelta
    try:
        from constance import config as constance_config
        timeout_seconds = int(getattr(constance_config, 'RIDER_ASSIGNMENT_TIMEOUT', 60) or 60)
    except Exception:
        timeout_seconds = RIDER_ASSIGNMENT_TIMEOUT_SECONDS
    cutoff = timezone.now() - timedelta(seconds=timeout_seconds)
    stale = Delivery.objects.filter(
        status=DeliveryStatus.ASSIGNED,
        assigned_at__lt=cutoff,
        is_deleted=False,
    )
    expired = 0
    for delivery in stale:
        rider = delivery.rider
        delivery.status = DeliveryStatus.PENDING
        delivery.rider = None
        delivery.assigned_at = None
        delivery.save(update_fields=['status', 'rider', 'assigned_at', 'updated_at'])
        if rider is not None:
            profile = getattr(rider, 'rider_profile', None)
            if profile is not None:
                profile.status = 'online'
                profile.is_available = True
                profile.save(update_fields=['status', 'is_available'])
        try:
            assign_rider_to_delivery(delivery)
            expired += 1
        except RiderNotAvailableError:
            from apps.notifications.services import notify_user
            notify_user(
                delivery.order.customer,
                'DELIVERY',
                'Delivery Update',
                'We are still looking for a rider for your order. Please stay tuned.',
                data={'order_id': str(delivery.order.id)},
            )
    if expired:
        logger.info('Expired and reassigned %s stale deliveries', expired)
    return expired


ALLOWED_DELIVERY_TRANSITIONS = {
    DeliveryStatus.PICKING_UP: {DeliveryStatus.ACCEPTED, DeliveryStatus.ASSIGNED},
    DeliveryStatus.PICKED_UP: {DeliveryStatus.PICKING_UP},
    DeliveryStatus.ON_THE_WAY: {DeliveryStatus.PICKED_UP, DeliveryStatus.PICKING_UP},
    DeliveryStatus.ARRIVED: {DeliveryStatus.ON_THE_WAY, DeliveryStatus.PICKED_UP},
    DeliveryStatus.DELIVERED: {DeliveryStatus.ARRIVED, DeliveryStatus.ON_THE_WAY, DeliveryStatus.PICKED_UP},
}

ORDER_STATUS_ON_TRANSITION = {
    DeliveryStatus.PICKED_UP: OrderStatus.PICKED_UP,
    DeliveryStatus.ON_THE_WAY: OrderStatus.ON_THE_WAY,
    DeliveryStatus.DELIVERED: OrderStatus.DELIVERED,
}


def apply_delivery_status_transition(delivery, new_status, updated_by=None):
    """Advance a delivery (and its order) through the rider lifecycle.

    Validates the transition, updates delivery/order timestamps, records an
    OrderStatusHistory entry and notifies the customer and restaurant.
    """
    new_status = new_status.upper()
    if new_status not in ALLOWED_DELIVERY_TRANSITIONS:
        raise ValueError(f'Unsupported delivery status: {new_status}')

    if delivery.status not in ALLOWED_DELIVERY_TRANSITIONS[new_status]:
        raise ValueError(
            f'Cannot transition delivery {delivery.id} from {delivery.status} to {new_status}'
        )

    from apps.notifications.services import notify_user
    from apps.orders.models import OrderStatusHistory

    now = timezone.now()
    old_status = delivery.status
    delivery.status = new_status

    if new_status == DeliveryStatus.PICKING_UP and not delivery.accepted_at:
        delivery.accepted_at = now
    if new_status == DeliveryStatus.PICKED_UP:
        delivery.picked_up_at = now
    if new_status == DeliveryStatus.ARRIVED:
        delivery.arrived_at = now
    if new_status == DeliveryStatus.DELIVERED:
        delivery.delivered_at = now
        delivery.payment_status = 'PAID'
        profile = getattr(delivery.rider, 'rider_profile', None)
        if profile is not None:
            profile.total_deliveries = (profile.total_deliveries or 0) + 1
            profile.status = 'online'
            profile.is_available = True
            profile.save(update_fields=['total_deliveries', 'status', 'is_available'])

    delivery.save()

    order = delivery.order
    order_status = ORDER_STATUS_ON_TRANSITION.get(new_status)
    if order_status is not None:
        order.status = order_status
        if new_status == DeliveryStatus.PICKED_UP:
            order.picked_up_at = now
        if new_status == DeliveryStatus.DELIVERED:
            order.delivered_at = now
        order.save(update_fields=['status', 'picked_up_at', 'delivered_at', 'updated_at'])

    if order_status is not None:
        notes = {
            DeliveryStatus.PICKED_UP: 'Order picked up by rider',
            DeliveryStatus.ON_THE_WAY: 'Order is on the way',
            DeliveryStatus.DELIVERED: 'Order delivered',
        }.get(new_status, f'Delivery status changed to {new_status}')
        OrderStatusHistory.objects.create(
            order=order,
            status=order_status,
            notes=notes,
            updated_by=updated_by,
        )

    if order_status is not None and old_status != new_status:
        notify_user(
            order.customer,
            'ORDER_STATUS',
            f'Order #{order.order_number} {order.get_status_display()}',
            f'Your order from {order.restaurant.name} has been updated.',
            data={'order_id': str(order.id), 'status': order.status},
        )

    if new_status in (DeliveryStatus.PICKED_UP, DeliveryStatus.DELIVERED):
        notify_user(
            order.restaurant.owner,
            'ORDER_STATUS',
            f'Order #{order.order_number} {order.get_status_display()}',
            f'Delivery for order #{order.order_number} is now {order.get_status_display()}.',
            data={'order_id': str(order.id), 'status': order.status},
        )

    return delivery


def calculate_delivery_eta(restaurant_location, customer_location, rider_location=None):
    if not restaurant_location or not customer_location:
        return None

    r_lat = restaurant_location.get('latitude') or (restaurant_location.get('location') or {}).get('latitude')
    r_lng = restaurant_location.get('longitude') or (restaurant_location.get('location') or {}).get('longitude')
    c_lat = customer_location.get('latitude') or (customer_location.get('location') or {}).get('latitude')
    c_lng = customer_location.get('longitude') or (customer_location.get('location') or {}).get('longitude')

    if not all([r_lat, r_lng, c_lat, c_lng]):
        return None

    distance_km = ((r_lng - c_lng)) ** 2 + ((r_lat - c_lat)) ** 2
    distance_km = distance_km ** 0.5 * 111

    prep_time_minutes = 20
    travel_minutes = (distance_km / 25) * 60
    return timezone.now() + timezone.timedelta(minutes=int(prep_time_minutes + travel_minutes))