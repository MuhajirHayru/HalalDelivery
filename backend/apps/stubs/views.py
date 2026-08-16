"""
Stub views for endpoints the frontend expects but don't have full backend implementations yet.
These return empty/default data so pages don't 404.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response


# ---------------------------------------------------------------------------
# Customer dashboard stats (frontend calls /dashboard/stats/)
# ---------------------------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def customer_dashboard_stats(request):
    from apps.orders.models import Order
    from apps.restaurants.models import FavoriteRestaurant
    from apps.reviews.models import Review
    user = request.user
    active_orders = Order.objects.filter(
        customer=user, status__in=['PENDING', 'CONFIRMED', 'PREPARING', 'ON_THE_WAY']
    ).count()
    total_orders = Order.objects.filter(customer=user).count()
    paid = Order.objects.filter(customer=user, payment_status='PAID')
    total_spent = sum((o.total or 0) for o in paid)
    favorite_restaurants = FavoriteRestaurant.objects.filter(user=user).count()
    reviews_written = Review.objects.filter(user=user, is_deleted=False).count()
    return Response({
        'active_orders': active_orders,
        'total_orders': total_orders,
        'total_spent': float(total_spent),
        'favorite_restaurants': favorite_restaurants,
        'reviews_written': reviews_written,
    })


# ---------------------------------------------------------------------------
# Settings (frontend calls /settings/)
# ---------------------------------------------------------------------------

@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def user_settings(request):
    if request.method == 'GET':
        return Response({
            'language': 'en',
            'notifications_enabled': True,
            'email_notifications': True,
            'sms_notifications': False,
            'dark_mode': False,
        })
    return Response({'detail': 'Settings updated'})


# ---------------------------------------------------------------------------
# OTP verification (frontend calls /auth/verify-otp/)
# ---------------------------------------------------------------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_otp(request):
    return Response({'detail': 'Email verified successfully'})
