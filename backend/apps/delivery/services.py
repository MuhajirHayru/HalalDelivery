from core.base import HAS_GEODJANGO
from django.db.models import Q, F, ExpressionWrapper, FloatField
from django.utils import timezone
from decimal import Decimal
import logging

try:
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import D
except Exception:
    Point = None
    D = None

from apps.riders.models import RiderProfile, RiderEarning
from apps.orders.models import Order, OrderStatusHistory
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
    now = timezone.now()

    eligible_riders = RiderProfile.objects.filter(
        is_available=True,
        is_verified=True,
        status='AVAILABLE',
        last_seen__gte=now - timezone.timedelta(minutes=10),
    ).select_related('rider')

    riders_with_location = []
    for rider in eligible_riders:
        if not rider.last_location:
            continue
        try:
            lat = float(rider.last_location.get('latitude', 0) or 0)
            lng = float(rider.last_location.get('longitude', 0) or 0)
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
            rider=rider.rider,
            status__in=[
                DeliveryStatus.ASSIGNED,
                DeliveryStatus.ACCEPTED,
                DeliveryStatus.PICKING_UP,
                DeliveryStatus.PICKED_UP,
                DeliveryStatus.ON_THE_WAY,
            ],
        ).count()

        score = Decimal('0')
        score += Decimal('40') * (1 - min(distance_km / search_radius, 1))
        score += Decimal('25') * (rider.rating / 5.0)
        score += Decimal('20') * (1 - min(active_deliveries / 3, 1))
        score += Decimal('15') * (1 if rider.vehicles.filter(is_verified=True).exists() else 0)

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
            delivery.rider = rider.rider
            delivery.status = DeliveryStatus.ASSIGNED
            delivery.assigned_at = timezone.now()
            delivery.metadata['assignment_score'] = str(score)
            delivery.metadata['assignment_attempt'] = attempt + 1
            delivery.save()

            if hasattr(rider, 'status'):
                rider.status = 'BUSY'
                rider.save()

            send_rider_assignment_notification(rider.rider, delivery)

            OrderStatusHistory.objects.create(
                order=delivery.order,
                status=OrderStatus.ASSIGNED,
                notes=f'Assigned to rider {rider.rider.get_full_name()}',
                updated_by=rider.rider,
            )

            logger.info(f'Assigned rider {rider.rider.id} to delivery {delivery.id}')
            return rider
        except RiderNotAvailableError:
            if attempt < 2:
                timezone.sleep(10)
                continue
            raise

    raise RiderNotAvailableError('Could not assign rider after retries')


def send_rider_assignment_notification(rider_user, delivery):
    order = delivery.order
    Notification.objects.create(
        user=rider_user,
        notification_type='DELIVERY_REQUEST',
        title=f'New Delivery Request #{order.order_number}',
        message=f'Pickup from {order.restaurant.name}',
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
        rider.status = 'AVAILABLE'
        rider.save()

    try:
        assign_rider_to_delivery(delivery)
    except RiderNotAvailableError:
        Notification.objects.create(
            user=delivery.order.customer,
            notification_type='DELIVERY_DELAYED',
            title='Delivery Update',
            message='We are searching for a new rider. Please stay tuned.',
            data={'order_id': str(delivery.order.id)},
            channel='PUSH',
        )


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