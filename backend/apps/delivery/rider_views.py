import math
from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Delivery, DeliveryStatus, DeliveryTracking, DeliveryProof
from .services import (
    handle_rider_rejection,
    apply_delivery_status_transition,
    expire_stale_assignments,
)
from .permissions import IsDeliveryRider
from core.exceptions import RiderNotAvailableError

ACTIVE_DELIVERY_STATUSES = (
    DeliveryStatus.ASSIGNED,
    DeliveryStatus.ACCEPTED,
    DeliveryStatus.PICKING_UP,
    DeliveryStatus.PICKED_UP,
    DeliveryStatus.ON_THE_WAY,
    DeliveryStatus.ARRIVED,
)


def _coordinate_pair(*candidates):
    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue
        try:
            latitude = float(candidate.get('latitude'))
            longitude = float(candidate.get('longitude'))
        except (TypeError, ValueError):
            continue
        if (
            math.isfinite(latitude)
            and math.isfinite(longitude)
            and -90 <= latitude <= 90
            and -180 <= longitude <= 180
        ):
            return {'latitude': latitude, 'longitude': longitude}
    return {}


def _delivery_requests_payload(deliveries):
    results = []
    for delivery in deliveries:
        order = delivery.order
        customer = order.customer
        dropoff = delivery.dropoff_location if isinstance(delivery.dropoff_location, dict) else {}
        pickup = delivery.pickup_location if isinstance(delivery.pickup_location, dict) else {}
        address = order.address
        pickup_coordinates = _coordinate_pair(
            pickup,
            {
                'latitude': order.restaurant.latitude,
                'longitude': order.restaurant.longitude,
            },
        )
        dropoff_coordinates = _coordinate_pair(
            dropoff,
            order.delivery_location,
            {
                'latitude': getattr(address, 'latitude', None),
                'longitude': getattr(address, 'longitude', None),
            },
        )
        pickup_address = ', '.join(
            part for part in (order.restaurant.street, order.restaurant.city) if part
        ) or pickup.get('address') or ''
        dropoff_address = (
            dropoff.get('address')
            or getattr(address, 'address_text', '')
            or getattr(address, 'street', '')
            or ''
        )
        results.append({
            'id': delivery.id,
            'orderId': order.id,
            'order_number': order.order_number,
            'order_type': order.order_type,
            'restaurant': {
                'name': order.restaurant.name,
                'address': pickup_address,
                'phone': order.restaurant.phone or '',
                **pickup_coordinates,
            },
            'customer': {
                'name': customer.full_name or customer.email,
                'address': dropoff_address,
                'phone': str(customer.phone) if customer.phone else '',
                **dropoff_coordinates,
            },
            'pickup_location': {**pickup, **pickup_coordinates},
            'dropoff_location': {**dropoff, **dropoff_coordinates},
            'delivery_notes': order.delivery_notes or '',
            'pickup_instructions': delivery.pickup_instructions or '',
            'dropoff_instructions': delivery.dropoff_instructions or '',
            'distance': float(delivery.distance_km) if delivery.distance_km else None,
            'earnings': float(delivery.earned_amount),
            'tip': float(delivery.tip_amount),
            'status': delivery.status,
            'createdAt': delivery.created_at.isoformat(),
        })
    return results


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_me(request):
    user = request.user
    profile = getattr(user, 'rider_profile', None)

    if request.method == 'GET':
        return Response({
            'id': user.id,
            'email': user.email,
            'full_name': user.full_name,
            'phone': str(user.phone) if user.phone else '',
            'avatar': user.avatar.url if user.avatar else '',
            'status': profile.status if profile else 'offline',
            'is_available': profile.is_available if profile else False,
            'is_verified': profile.is_verified if profile else False,
            'vehicle_type': profile.vehicle_type if profile else '',
            'license_number': profile.license_number if profile else '',
            'current_location': profile.current_location if profile else {},
            'last_location_updated_at': profile.last_location_updated_at if profile else None,
            'rating_avg': float(profile.rating_avg) if profile else 0.0,
            'total_deliveries': profile.total_deliveries if profile else 0,
        })

    if profile is None:
        from apps.accounts.models import RiderProfile
        profile = RiderProfile.objects.create(user=user)

    allowed = ('vehicle_type', 'license_number', 'status', 'is_available', 'current_location')
    for field in allowed:
        if field in request.data:
            value = request.data[field]
            if field == 'status':
                value = 'online' if value == 'online' else 'offline'
                if value == 'online' and request.data.get('is_available', True) is not False:
                    profile.is_available = True
                if value == 'offline':
                    has_active = Delivery.objects.filter(
                        rider=user, status__in=ACTIVE_DELIVERY_STATUSES, is_deleted=False
                    ).exists()
                    if has_active:
                        return Response(
                            {'error': 'Cannot go offline while you have active deliveries'},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    profile.is_available = False
                    profile.current_location = {}
                    profile.last_location_updated_at = None
                profile.status = value
            elif field == 'is_available':
                profile.is_available = bool(value)
            elif field == 'current_location':
                if isinstance(value, dict):
                    profile.current_location = {
                        'latitude': value.get('latitude'),
                        'longitude': value.get('longitude'),
                    }
                    profile.last_location_updated_at = timezone.now()
            else:
                setattr(profile, field, value)
    profile.save()

    return Response({'status': 'updated', 'profile_status': profile.status})


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_stats(request):
    user = request.user
    profile = getattr(user, 'rider_profile', None)
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())

    done_today = Delivery.objects.filter(
        rider=user, status=DeliveryStatus.DELIVERED, delivered_at__gte=today_start, is_deleted=False
    )
    done_week = Delivery.objects.filter(
        rider=user, status=DeliveryStatus.DELIVERED, delivered_at__gte=week_start, is_deleted=False
    )
    done_total = Delivery.objects.filter(rider=user, status=DeliveryStatus.DELIVERED, is_deleted=False)

    from django.db.models import Sum
    today_earnings = done_today.aggregate(total=Sum('earned_amount'))['total'] or 0
    weekly_earnings = done_week.aggregate(total=Sum('earned_amount'))['total'] or 0
    total_earnings = done_total.aggregate(total=Sum('earned_amount'))['total'] or 0

    return Response({
        'active_deliveries': Delivery.objects.filter(
            rider=user, status__in=ACTIVE_DELIVERY_STATUSES, is_deleted=False
        ).count(),
        'deliveries_today': done_today.count(),
        'earnings_today': float(today_earnings),
        'earnings_this_week': float(weekly_earnings),
        'weekly_earnings': float(weekly_earnings),
        'total_earnings': float(total_earnings),
        'rating': float(profile.rating_avg) if profile else 0.0,
        'total_deliveries': (profile.total_deliveries if profile else 0) or done_total.count(),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_delivery_requests(request):
    expire_stale_assignments()
    deliveries = Delivery.objects.filter(
        rider=request.user, status=DeliveryStatus.ASSIGNED, is_deleted=False
    ).select_related('order', 'order__customer', 'order__restaurant', 'order__address')
    results = _delivery_requests_payload(deliveries)
    return Response({'results': results, 'count': len(results)})


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_deliveries(request):
    qs = Delivery.objects.filter(rider=request.user, is_deleted=False).select_related(
        'order', 'order__customer', 'order__restaurant'
    )
    status_param = request.query_params.get('status')
    if status_param:
        qs = qs.filter(status=status_param.upper())
    results = _delivery_requests_payload(qs)
    return Response({'results': results, 'count': len(results)})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_delivery_accept(request, pk=None):
    delivery = Delivery.objects.filter(pk=pk, rider=request.user, is_deleted=False).first()
    if delivery is None:
        return Response({'error': 'Delivery not found'}, status=status.HTTP_404_NOT_FOUND)
    if delivery.status != DeliveryStatus.ASSIGNED:
        return Response(
            {'error': f'Delivery is already {"in progress" if delivery.status in ACTIVE_DELIVERY_STATUSES else "closed"}'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    delivery.status = DeliveryStatus.ACCEPTED
    delivery.accepted_at = timezone.now()
    delivery.save(update_fields=['status', 'accepted_at', 'updated_at'])

    order = delivery.order
    from apps.orders.models import OrderStatusHistory, OrderStatus
    OrderStatusHistory.objects.create(
        order=order,
        status=OrderStatus.ASSIGNED,
        notes=f'Rider {request.user.full_name or request.user.email} accepted the delivery',
        updated_by=request.user,
    )
    if order.status not in (
        OrderStatus.ASSIGNED,
        OrderStatus.PICKED_UP,
        OrderStatus.ON_THE_WAY,
        OrderStatus.DELIVERED,
        OrderStatus.CANCELLED,
        OrderStatus.REFUNDED,
    ):
        order.status = OrderStatus.ASSIGNED
        order.save(update_fields=['status', 'updated_at'])

    from apps.notifications.services import notify_user
    notify_user(
        order.customer,
        'DELIVERY',
        'Delivery Request Accepted',
        f'{request.user.full_name or request.user.email} will deliver your order from {order.restaurant.name}.',
        data={'delivery_id': str(delivery.id), 'order_id': str(order.id)},
    )
    return Response({'message': 'Delivery accepted', 'delivery_id': delivery.id})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_delivery_reject(request, pk=None):
    delivery = Delivery.objects.filter(pk=pk, rider=request.user, is_deleted=False).first()
    if delivery is None:
        return Response({'error': 'Delivery not found'}, status=status.HTTP_404_NOT_FOUND)
    if delivery.status != DeliveryStatus.ASSIGNED:
        return Response({'error': 'Delivery is not in an assignable state'}, status=status.HTTP_400_BAD_REQUEST)
    handle_rider_rejection(delivery, request.user.rider_profile)
    return Response({'message': 'Delivery rejected, reassigning...'})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_delivery_status(request, pk=None):
    delivery = Delivery.objects.filter(pk=pk, rider=request.user, is_deleted=False).first()
    if delivery is None:
        return Response({'error': 'Delivery not found'}, status=status.HTTP_404_NOT_FOUND)

    new_status = (request.data.get('status') or '').upper()
    try:
        apply_delivery_status_transition(delivery, new_status, updated_by=request.user)
    except ValueError as exc:
        return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response({'message': f'Delivery status updated to {new_status}', 'status': delivery.status})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_delivery_proof(request, pk=None):
    delivery = Delivery.objects.filter(pk=pk, rider=request.user, is_deleted=False).first()
    if delivery is None:
        return Response({'error': 'Delivery not found'}, status=status.HTTP_404_NOT_FOUND)

    photo = request.FILES.get('photo')
    signature = request.FILES.get('signature')
    notes = request.data.get('notes', '')

    if not photo and not signature and not notes:
        return Response(
            {'error': 'Provide a photo, signature or notes as proof of delivery'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    proof = DeliveryProof.objects.create(
        delivery=delivery, photo=photo, signature=signature, notes=notes
    )

    if delivery.status != DeliveryStatus.DELIVERED:
        try:
            apply_delivery_status_transition(delivery, DeliveryStatus.DELIVERED, updated_by=request.user)
        except ValueError:
            pass

    from .serializers import DeliveryProofSerializer
    return Response(DeliveryProofSerializer(proof).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsDeliveryRider])
def rider_location(request):
    latitude = request.data.get('latitude')
    longitude = request.data.get('longitude')
    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        return Response({'error': 'latitude and longitude are required'}, status=status.HTTP_400_BAD_REQUEST)
    if (
        not math.isfinite(latitude)
        or not math.isfinite(longitude)
        or not -90 <= latitude <= 90
        or not -180 <= longitude <= 180
    ):
        return Response({'error': 'latitude or longitude is out of range'}, status=status.HTTP_400_BAD_REQUEST)

    profile = getattr(request.user, 'rider_profile', None)
    if profile is None:
        return Response({'error': 'Rider profile not found'}, status=status.HTTP_404_NOT_FOUND)

    profile.current_location = {'latitude': latitude, 'longitude': longitude}
    profile.last_location_updated_at = timezone.now()
    profile.save(update_fields=['current_location', 'last_location_updated_at', 'updated_at'])

    active_delivery = Delivery.objects.filter(
        rider=request.user,
        status__in=(
            DeliveryStatus.ACCEPTED,
            DeliveryStatus.PICKING_UP,
            DeliveryStatus.PICKED_UP,
            DeliveryStatus.ON_THE_WAY,
            DeliveryStatus.ARRIVED,
        ),
        is_deleted=False,
    ).order_by('-created_at').first()

    if active_delivery is not None:
        DeliveryTracking.objects.create(
            delivery=active_delivery,
            latitude=latitude,
            longitude=longitude,
            accuracy=request.data.get('accuracy'),
            speed=request.data.get('speed'),
            heading=request.data.get('heading'),
        )

    return Response({
        'status': 'ok',
        'last_location_updated_at': profile.last_location_updated_at,
    })
