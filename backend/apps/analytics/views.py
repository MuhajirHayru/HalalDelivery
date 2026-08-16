from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Q, Avg
from django.utils import timezone
from datetime import timedelta

from .models import AnalyticsEvent, DailyAnalytics, RestaurantAnalytics, RiderAnalytics
from .serializers import AnalyticsEventSerializer, DailyAnalyticsSerializer, RestaurantAnalyticsSerializer, RiderAnalyticsSerializer
from core.permissions import IsAdminOrSuperAdmin
from django.contrib.auth import get_user_model

User = get_user_model()
from ..restaurants.models import Restaurant
from ..orders.models import Order
from ..accounts.models import RiderProfile
from ..payments.models import PaymentTransaction, PaymentStatus


class AnalyticsEventViewSet(viewsets.ModelViewSet):
    serializer_class = AnalyticsEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return AnalyticsEvent.objects.all().order_by('-created_at')
        return AnalyticsEvent.objects.filter(user=user).order_by('-created_at')


class DailyAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = DailyAnalyticsSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = DailyAnalytics.objects.all().order_by('-date')


class RestaurantAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RestaurantAnalyticsSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = RestaurantAnalytics.objects.all().order_by('-date')


class RiderAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RiderAnalyticsSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = RiderAnalytics.objects.all().order_by('-date')


@api_view(['GET'])
@permission_classes([IsAdminOrSuperAdmin])
def admin_dashboard_stats(request):
    now = timezone.now()
    today = now.date()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    last_month_start = (month_start - timedelta(days=1)).replace(day=1)

    total_users = User.objects.filter(is_deleted=False).count()
    customer_count = User.objects.filter(is_deleted=False, role='CUSTOMER').count()
    restaurant_owner_count = User.objects.filter(is_deleted=False, role='RESTAURANT_OWNER').count()
    rider_count = User.objects.filter(is_deleted=False, role='DELIVERY_RIDER').count()
    admin_count = User.objects.filter(is_deleted=False, role__in=['ADMIN', 'SUPER_ADMIN']).count()
    new_users_today = User.objects.filter(is_deleted=False, created_at__date=today).count()

    total_restaurants = Restaurant.objects.filter(is_deleted=False).count()
    approved_restaurants = Restaurant.objects.filter(status='APPROVED', is_deleted=False).count()
    pending_restaurants = Restaurant.objects.filter(status='PENDING', is_deleted=False).count()
    rejected_restaurants = Restaurant.objects.filter(status='REJECTED', is_deleted=False).count()

    total_orders = Order.objects.filter(is_deleted=False).count()
    today_orders = Order.objects.filter(created_at__date=today, is_deleted=False).count()
    week_orders = Order.objects.filter(created_at__date__gte=week_start, is_deleted=False).count()
    month_orders = Order.objects.filter(created_at__date__gte=month_start, is_deleted=False).count()

    orders_by_status = Order.objects.filter(
        is_deleted=False, created_at__date__gte=month_start
    ).values('status').annotate(count=Count('id'))

    total_revenue = PaymentTransaction.objects.filter(
        status=PaymentStatus.COMPLETED
    ).aggregate(total=Sum('amount'))['total'] or 0
    monthly_revenue = PaymentTransaction.objects.filter(
        status=PaymentStatus.COMPLETED, created_at__date__gte=month_start
    ).aggregate(total=Sum('amount'))['total'] or 0
    today_revenue = PaymentTransaction.objects.filter(
        status=PaymentStatus.COMPLETED, created_at__date=today
    ).aggregate(total=Sum('amount'))['total'] or 0

    total_riders = RiderProfile.objects.count()
    active_riders = RiderProfile.objects.filter(
        status__in=['online', 'on_delivery'], is_verified=True
    ).count()
    pending_rider_verifications = RiderProfile.objects.filter(is_verified=False).count()

    top_restaurants = Restaurant.objects.filter(
        status='APPROVED', is_deleted=False
    ).order_by('-rating')[:5].values('id', 'name', 'rating', 'review_count')

    recent_orders = Order.objects.filter(is_deleted=False).order_by('-created_at')[:10].values(
        'id', 'order_number', 'status', 'total', 'created_at', 'restaurant__name', 'customer__email'
    )

    recent_users = User.objects.filter(is_deleted=False).order_by('-created_at')[:10].values(
        'id', 'email', 'full_name', 'role', 'status', 'is_verified', 'created_at'
    )

    return Response({
        'total_users': total_users,
        'customer_count': customer_count,
        'restaurant_owner_count': restaurant_owner_count,
        'rider_count': rider_count,
        'admin_count': admin_count,
        'new_users_today': new_users_today,
        'total_restaurants': total_restaurants,
        'approved_restaurants': approved_restaurants,
        'pending_restaurants': pending_restaurants,
        'rejected_restaurants': rejected_restaurants,
        'total_orders': total_orders,
        'today_orders': today_orders,
        'week_orders': week_orders,
        'month_orders': month_orders,
        'orders_by_status': list(orders_by_status),
        'total_revenue': total_revenue,
        'monthly_revenue': monthly_revenue,
        'today_revenue': today_revenue,
        'total_riders': total_riders,
        'active_riders': active_riders,
        'pending_rider_verifications': pending_rider_verifications,
        'pending_verifications': pending_rider_verifications + pending_restaurants,
        'top_restaurants': list(top_restaurants),
        'recent_orders': list(recent_orders),
        'recent_users': list(recent_users),
        'periods': {
            'today': str(today),
            'week_start': str(week_start),
            'month_start': str(month_start),
        },
    })
