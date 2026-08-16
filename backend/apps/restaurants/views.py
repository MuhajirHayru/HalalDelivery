from rest_framework import serializers, viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from core.base import HAS_GEODJANGO
from django.db.models import Q, Count, Sum
from django.utils import timezone

try:
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import D
except Exception:
    Point = None
    D = None

from .models import Restaurant, RestaurantStaff
from .serializers import (
    RestaurantSerializer,
    RestaurantCreateSerializer,
    RestaurantOwnerSerializer,
    RestaurantStaffSerializer,
)
from .services import restaurants_for_user
from core.permissions import IsRestaurantOwner, IsAdminOrSuperAdmin
from apps.accounts.models import AuditLog
from django.contrib.auth import get_user_model

User = get_user_model()


import math


def _safe_float(value, default=None):
    """Parse float from user input, rejecting NaN and Infinity."""
    try:
        result = float(value)
        if math.isnan(result) or math.isinf(result):
            return default
        return result
    except (TypeError, ValueError):
        return default


class RestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RestaurantSerializer
    permission_classes = [AllowAny]
    filterset_class = None

    def get_queryset(self):
        queryset = Restaurant.objects.filter(status='APPROVED', is_deleted=False, accepts_orders=True)
        city_id = self.request.query_params.get('city_id')
        lat = self.request.query_params.get('lat')
        lng = self.request.query_params.get('lng')
        radius = _safe_float(self.request.query_params.get('radius', 10), default=10)
        cuisine = self.request.query_params.get('cuisine')
        rating = self.request.query_params.get('rating')
        verified = self.request.query_params.get('verified')
        search = self.request.query_params.get('search')
        if city_id:
            queryset = queryset.filter(city_id=city_id)
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(brand_name__icontains=search)
                | Q(cuisine_types__icontains=search)
                | Q(city__icontains=search)
            )
        if HAS_GEODJANGO and lat and lng and Point is not None:
            lat_f = _safe_float(lat)
            lng_f = _safe_float(lng)
            if lat_f is None or lng_f is None:
                return queryset.none()
            user_location = Point(lng_f, lat_f, srid=4326)
            queryset = queryset.filter(location__distance_lte=(user_location, D(km=radius)))
        if cuisine:
            queryset = queryset.filter(cuisine_types__icontains=cuisine)
        if rating:
            rating_f = _safe_float(rating)
            if rating_f is not None:
                queryset = queryset.filter(rating__gte=rating_f)
        if verified == 'true':
            queryset = queryset.filter(is_verified=True)
        return queryset

    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def menu(self, request, pk=None):
        """Public menu for a restaurant (categories + available foods)."""
        from apps.menu.models import Food, MenuCategory
        from apps.menu.public import public_food_payload
        restaurant = self.get_object()
        foods = Food.objects.filter(
            restaurant=restaurant, status='AVAILABLE',
        ).select_related('category').prefetch_related('images')
        food_data = [public_food_payload(food) for food in foods]
        categories = MenuCategory.objects.filter(
            restaurant=restaurant, is_active=True
        ).order_by('sort_order')
        category_data = [{'id': c.id, 'name': c.name} for c in categories]
        return Response({'restaurant': RestaurantSerializer(restaurant).data, 'foods': food_data, 'categories': category_data})


class RestaurantOwnerViewSet(viewsets.ModelViewSet):
    serializer_class = RestaurantOwnerSerializer
    permission_classes = [IsAuthenticated, IsRestaurantOwner]

    def get_queryset(self):
        return Restaurant.objects.filter(owner=self.request.user, is_deleted=False)

    def get_serializer_class(self):
        if self.action == 'list':
            return RestaurantOwnerSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return RestaurantCreateSerializer
        return RestaurantSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['patch'])
    def toggle_open(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.is_open_now = not restaurant.is_open_now
        restaurant.save()
        return Response({'is_open_now': restaurant.is_open_now})

    @action(detail=True, methods=['patch'])
    def clear_image(self, request, pk=None):
        """Remove the restaurant logo or cover/banner image."""
        field = request.data.get('field')
        if field not in ('logo', 'cover_image'):
            return Response(
                {'error': 'field must be "logo" or "cover_image"'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        restaurant = self.get_object()
        current = getattr(restaurant, field)
        setattr(restaurant, field, None)
        restaurant.save(update_fields=[field])
        if current:
            current.delete(save=False)
        AuditLog.record(
            request.user, 'DELETE', 'Restaurant', restaurant.id,
            {field: 'removed'}, request,
        )
        return Response({'ok': True, field: None})

    @action(detail=True, methods=['get'])
    def staff(self, request, pk=None):
        restaurant = self.get_object()
        members = restaurant.staff.filter(is_active=True).select_related('user')
        serializer = RestaurantStaffSerializer(members, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def add_staff(self, request, pk=None):
        restaurant = self.get_object()
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        user = User.objects.filter(id=user_id).first()
        if not user:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
        if user.role not in ('RESTAURANT_STAFF', 'RESTAURANT_OWNER', 'CUSTOMER', 'DELIVERY_RIDER'):
            return Response(
                {'error': 'User is not eligible to be restaurant staff'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if user.role != 'RESTAURANT_STAFF':
            user.role = 'RESTAURANT_STAFF'
            user.save(update_fields=['role'])
        member, created = RestaurantStaff.objects.get_or_create(
            restaurant=restaurant,
            user=user,
            defaults={
                'can_manage_menu': bool(request.data.get('can_manage_menu', True)),
                'can_manage_orders': bool(request.data.get('can_manage_orders', True)),
            },
        )
        if not created:
            member.is_active = True
            member.can_manage_menu = bool(request.data.get('can_manage_menu', True))
            member.can_manage_orders = bool(request.data.get('can_manage_orders', True))
            member.save()
        AuditLog.record(
            request.user, 'CREATE', 'RestaurantStaff', member.id,
            {'restaurant': restaurant.id, 'user': user.id}, request,
        )
        return Response(RestaurantStaffSerializer(member, context={'request': request}).data)

    @action(detail=True, methods=['post'])
    def remove_staff(self, request, pk=None):
        restaurant = self.get_object()
        user_id = request.data.get('user_id')
        if not user_id:
            return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        removed, _ = restaurant.staff.filter(user_id=user_id).delete()
        if removed:
            AuditLog.record(
                request.user, 'DELETE', 'RestaurantStaff', user_id,
                {'restaurant': restaurant.id}, request,
            )
            return Response({'removed': True})
        return Response({'error': 'Staff member not found'}, status=status.HTTP_404_NOT_FOUND)


class AdminRestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = '__all__'
        read_only_fields = ('id', 'slug', 'rating', 'review_count', 'created_at', 'updated_at')

class AdminRestaurantViewSet(viewsets.ModelViewSet):
    """Admin-only restaurant management."""
    serializer_class = AdminRestaurantSerializer
    permission_classes = [IsAdminOrSuperAdmin]

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return AdminRestaurantSerializer
        return RestaurantSerializer

    def get_queryset(self):
        qs = Restaurant.objects.filter(is_deleted=False).order_by('-created_at')
        rest_status = self.request.query_params.get('status')
        search = self.request.query_params.get('search')
        is_verified = self.request.query_params.get('is_verified')

        if rest_status:
            qs = qs.filter(status=rest_status)
        if is_verified is not None:
            qs = qs.filter(is_verified=is_verified.lower() == 'true')
        if search:
            qs = qs.filter(
                Q(name__icontains=search) |
                Q(owner__email__icontains=search) |
                Q(cuisine_types__icontains=search)
            )
        return qs

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.status = 'APPROVED'
        restaurant.save()
        AuditLog.record(request.user, 'APPROVE', 'Restaurant', restaurant.id, {}, request)
        return Response({'status': 'approved', 'restaurant_id': restaurant.id})

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.status = 'REJECTED'
        restaurant.rejection_reason = request.data.get('reason', '')
        restaurant.save()
        AuditLog.record(request.user, 'REJECT', 'Restaurant', restaurant.id, {'reason': restaurant.rejection_reason}, request)
        return Response({'status': 'rejected', 'restaurant_id': restaurant.id})

    @action(detail=True, methods=['post'])
    def verify_restaurant(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.is_verified = True
        restaurant.save()
        AuditLog.record(request.user, 'UPDATE', 'Restaurant', restaurant.id, {'is_verified': True}, request)
        return Response({'is_verified': True, 'restaurant_id': restaurant.id})

    @action(detail=True, methods=['post'])
    def suspend(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.status = 'SUSPENDED'
        restaurant.accepts_orders = False
        restaurant.save()
        AuditLog.record(request.user, 'SUSPEND', 'Restaurant', restaurant.id, {}, request)
        return Response({'status': 'suspended', 'restaurant_id': restaurant.id})

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        restaurant = self.get_object()
        restaurant.status = 'APPROVED'
        restaurant.accepts_orders = True
        restaurant.save()
        AuditLog.record(request.user, 'UPDATE', 'Restaurant', restaurant.id, {'status': 'APPROVED'}, request)
        return Response({'status': 'approved', 'restaurant_id': restaurant.id})

    @action(detail=False, methods=['get'])
    def pending(self, request):
        pending = Restaurant.objects.filter(status='PENDING', is_deleted=False).order_by('-created_at')
        serializer = RestaurantSerializer(pending, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        total = Restaurant.objects.filter(is_deleted=False).count()
        by_status = Restaurant.objects.filter(is_deleted=False).values('status').annotate(count=Count('id'))
        top_rated = Restaurant.objects.filter(
            status='APPROVED', is_deleted=False
        ).order_by('-rating')[:5].values('id', 'name', 'rating', 'review_count')
        recent = Restaurant.objects.filter(is_deleted=False).order_by('-created_at')[:10].values(
            'id', 'name', 'status', 'rating', 'is_verified', 'created_at'
        )
        return Response({
            'total': total,
            'by_status': list(by_status),
            'top_rated': list(top_rated),
            'recent': list(recent),
        })


from rest_framework.decorators import api_view, permission_classes as perm_classes

@api_view(['GET'])
@perm_classes([IsAuthenticated])
def restaurant_dashboard_stats(request):
    """Stats for restaurant owner dashboard."""
    from apps.orders.models import Order
    from apps.menu.models import Food

    user = request.user
    restaurants = restaurants_for_user(user).filter(is_deleted=False)

    if not restaurants.exists():
        return Response({
            'restaurants': [],
            'today_orders': 0,
            'today_revenue': '0',
            'average_rating': '0',
            'active_orders': 0,
            'menu_items': 0,
        })

    today = timezone.now().date()
    today_start = timezone.make_aware(timezone.datetime.combine(today, timezone.datetime.min.time()))

    total_today_orders = 0
    total_today_revenue = 0.0
    total_rating = 0.0
    total_active = 0
    total_menu_items = 0
    restaurant_data = []

    for r in restaurants:
        today_orders = Order.objects.filter(restaurant=r, created_at__gte=today_start)
        today_count = today_orders.count()
        today_rev = sum(float(o.total) for o in today_orders if o.payment_status == 'PAID')
        active = Order.objects.filter(
            restaurant=r, status__in=['CONFIRMED', 'PREPARING', 'READY_FOR_PICKUP', 'ASSIGNED', 'PICKED_UP']
        ).count()
        menu_count = Food.objects.filter(restaurant=r, status='AVAILABLE').count()

        total_today_orders += today_count
        total_today_revenue += today_rev
        total_rating += float(r.rating or 0)
        total_active += active
        total_menu_items += menu_count

        restaurant_data.append({
            'id': r.id,
            'name': r.name,
            'status': r.status,
            'is_open_now': r.is_open_now,
            'rating': str(r.rating),
            'review_count': r.review_count,
        })

    count = restaurants.count()
    return Response({
        'restaurants': restaurant_data,
        'today_orders': total_today_orders,
        'today_revenue': str(total_today_revenue),
        'average_rating': str(round(total_rating / count, 1)) if count else '0',
        'active_orders': total_active,
        'menu_items': total_menu_items,
    })
