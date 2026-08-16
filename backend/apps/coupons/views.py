from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from decimal import Decimal

from .models import Coupon, CouponUsage
from .serializers import CouponSerializer, CouponCreateSerializer, CouponUsageSerializer


class CouponViewSet(viewsets.ModelViewSet):
    serializer_class = CouponSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return CouponCreateSerializer
        return CouponSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return Coupon.objects.all().order_by('-created_at')
        elif user.role in ('RESTAURANT_OWNER', 'RESTAURANT_STAFF'):
            return Coupon.objects.filter(restaurant__owner=user).order_by('-created_at')
        return Coupon.objects.filter(is_active=True, valid_from__lte=timezone.now(), valid_to__gte=timezone.now()).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=False, methods=['post'])
    def validate(self, request):
        code = request.data.get('code')
        order_amount = request.data.get('order_amount', 0)
        try:
            coupon = Coupon.objects.get(code=code)
        except Coupon.DoesNotExist:
            return Response({'valid': False, 'error': 'Invalid coupon code'}, status=status.HTTP_404_NOT_FOUND)
        if not coupon.is_valid:
            return Response({'valid': False, 'error': 'Coupon is not valid'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            order_amount = Decimal(str(order_amount))
        except Exception:
            return Response({'valid': False, 'error': 'Invalid order amount'}, status=status.HTTP_400_BAD_REQUEST)
        if order_amount < coupon.min_order_amount:
            return Response({'valid': False, 'error': 'Minimum order amount not met'}, status=status.HTTP_400_BAD_REQUEST)
        discount = coupon.discount_value
        if coupon.discount_type == 'PERCENTAGE':
            discount = (coupon.discount_value / Decimal('100')) * order_amount
            if coupon.max_discount_amount and discount > coupon.max_discount_amount:
                discount = coupon.max_discount_amount
        return Response({'valid': True, 'discount': discount, 'coupon': CouponSerializer(coupon).data})


class CouponUsageViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CouponUsageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return CouponUsage.objects.all().order_by('-created_at')
        return CouponUsage.objects.filter(user=user).order_by('-created_at')
