import logging
from decimal import Decimal
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta

from .models import PaymentTransaction, PaymentRefund, SavedPaymentMethod, PaymentMethod, PaymentStatus
from .serializers import PaymentTransactionSerializer, PaymentRefundSerializer, SavedPaymentMethodSerializer
from .services import chapa_service
from core.permissions import IsAdminOrSuperAdmin, IsSuperAdmin

logger = logging.getLogger(__name__)


class PaymentTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentTransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return PaymentTransaction.objects.all().order_by('-created_at')
        return PaymentTransaction.objects.filter(user=user).order_by('-created_at')


class PaymentRefundViewSet(viewsets.ModelViewSet):
    serializer_class = PaymentRefundSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('SUPER_ADMIN', 'ADMIN'):
            return PaymentRefund.objects.all().order_by('-created_at')
        return PaymentRefund.objects.filter(payment__user=user).order_by('-created_at')


class SavedPaymentMethodViewSet(viewsets.ModelViewSet):
    serializer_class = SavedPaymentMethodSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedPaymentMethod.objects.filter(user=self.request.user, is_active=True)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initialize_chapa_payment(request):
    """Initialize a Chapa payment for an order or a wallet top-up."""
    order_id = request.data.get('order_id')
    amount = request.data.get('amount')
    currency = request.data.get('currency', 'ETB')
    force_retry = request.data.get('retry') in (True, 'true', 'True', 1)

    if not order_id and not amount:
        return Response({'error': 'order_id or amount is required'}, status=400)

    try:
        amount = Decimal(str(amount)) if amount else Decimal('0')
    except (TypeError, ValueError):
        return Response({'error': 'Invalid amount'}, status=400)

    from ..orders.models import Order
    from constance import config as constance_config

    platform_currency = getattr(constance_config, 'PLATFORM_CURRENCY', 'ETB') or 'ETB'

    order = None
    if order_id:
        try:
            order = Order.objects.get(id=order_id, customer=request.user, is_deleted=False)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=404)
        if order.payment_status == 'PAID':
            return Response({'error': 'Order already paid'}, status=400)
        # Backend is the source of truth for the amount and currency.
        amount = order.total
        currency = order.currency or platform_currency
    else:
        currency = currency or platform_currency
        if amount <= 0:
            return Response({'error': 'Invalid amount'}, status=400)

    # Prevent duplicate initialization: reuse an existing non-terminal Chapa
    # transaction for this order unless an explicit retry is requested.
    if order is not None and not force_retry:
        existing = PaymentTransaction.objects.filter(
            order=order,
            payment_method=PaymentMethod.CHAPA,
            status__in=[PaymentStatus.PENDING, PaymentStatus.PROCESSING],
        ).order_by('-created_at').first()
        if existing is not None:
            checkout_url = existing.metadata.get('checkout_url')
            if checkout_url:
                return Response({
                    'checkout_url': checkout_url,
                    'tx_ref': existing.transaction_id,
                    'transaction_id': existing.id,
                    'reused': True,
                })
    elif order is not None and force_retry:
        PaymentTransaction.objects.filter(
            order=order,
            payment_method=PaymentMethod.CHAPA,
            status__in=[PaymentStatus.PENDING, PaymentStatus.PROCESSING],
        ).update(status=PaymentStatus.FAILED)

    transaction = PaymentTransaction.objects.create(
        user=request.user,
        payment_method=PaymentMethod.CHAPA,
        amount=amount,
        currency=currency,
        order=order,
        status=PaymentStatus.PENDING,
        metadata={'purpose': 'wallet_topup'} if order is None else {},
    )

    user_name = request.user.full_name or request.user.email or ''
    user_phone = str(request.user.phone or '')
    result = chapa_service.initialize_payment(
        transaction=transaction,
        user_email=request.user.email or '',
        user_name=user_name,
        user_phone=user_phone,
    )

    if result['success']:
        return Response({
            'checkout_url': result['checkout_url'],
            'tx_ref': result['tx_ref'],
            'transaction_id': transaction.id,
        })
    else:
        return Response({'error': result.get('error')}, status=400)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_chapa_payment(request):
    """Manually verify a Chapa payment and update the order when paid."""
    tx_ref = request.data.get('tx_ref')
    if not tx_ref:
        return Response({'error': 'tx_ref is required'}, status=400)

    result = chapa_service.verify_payment(tx_ref)

    if result['success']:
        transaction = PaymentTransaction.objects.filter(
            transaction_id=tx_ref, user=request.user
        ).first()

        if transaction is not None:
            if result.get('status') == 'success':
                _mark_payment_completed(transaction, result.get('reference') or tx_ref)
            elif result.get('status') == 'failed':
                if transaction.status != PaymentStatus.COMPLETED:
                    transaction.status = PaymentStatus.FAILED
                    transaction.metadata = {
                        **transaction.metadata,
                        'verification_data': result.get('metadata'),
                    }
                    transaction.save()

        return Response({
            'tx_ref': tx_ref,
            'status': result.get('status'),
            'verification': result,
        })
    else:
        return Response({'error': result.get('error')}, status=400)


def _mark_payment_completed(transaction: PaymentTransaction, external_reference: str) -> None:
    """Mark a transaction completed and update its order (idempotent)."""
    was_completed = transaction.status == PaymentStatus.COMPLETED
    order_already_paid = transaction.order is not None and transaction.order.payment_status == 'PAID'

    transaction.status = PaymentStatus.COMPLETED
    transaction.paid_at = transaction.paid_at or timezone.now()
    transaction.external_transaction_id = external_reference
    transaction.save()

    if transaction.order is not None and not (was_completed and order_already_paid):
        from ..orders.models import OrderStatusHistory, OrderStatus as OS
        order = transaction.order
        order.payment_status = 'PAID'
        order.save()
        if not was_completed:
            OrderStatusHistory.objects.create(
                order=order,
                status=OS.CONFIRMED,
                notes='Payment confirmed via Chapa',
            )
    elif transaction.order is None and transaction.metadata.get('purpose') == 'wallet_topup':
        credit_wallet_for_topup(transaction)


def credit_wallet_for_topup(transaction: PaymentTransaction) -> None:
    """Credit a user's wallet for a completed wallet top-up (idempotent)."""
    if transaction.metadata.get('wallet_credited'):
        return
    from apps.wallets.models import Wallet, WalletTransaction, TransactionType
    from decimal import Decimal
    wallet, _ = Wallet.objects.get_or_create(
        user=transaction.user,
        defaults={'currency': transaction.currency or 'ETB'},
    )
    wallet.balance = wallet.balance + Decimal(str(transaction.amount))
    wallet.save(update_fields=['balance', 'updated_at'])
    WalletTransaction.objects.create(
        wallet=wallet,
        user=transaction.user,
        transaction_type=TransactionType.CREDIT,
        amount=transaction.amount,
        currency=wallet.currency or transaction.currency or 'ETB',
        reference=transaction.transaction_id,
        description='Wallet top-up via Chapa',
        balance_after=wallet.balance,
        metadata={'payment_transaction_id': str(transaction.id)},
    )
    transaction.metadata = {**transaction.metadata, 'wallet_credited': True}
    transaction.save(update_fields=['metadata', 'updated_at'])


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@csrf_exempt
def chapa_webhook(request):
    """Handle Chapa webhook (POST) and legacy callback (GET) notifications."""
    payload = None
    raw_body = request.body or b''

    if request.method == 'GET':
        # Legacy callback: Chapa calls callback_url with query params.
        payload = {
            'tx_ref': request.query_params.get('tx_ref') or request.query_params.get('trx_ref'),
            'reference': request.query_params.get('ref_id') or request.query_params.get('reference'),
            'status': request.query_params.get('status'),
        }
        if not payload['tx_ref'] or not payload['status']:
            return Response({'error': 'Invalid callback'}, status=400)
    else:
        try:
            import json
            payload = json.loads(raw_body)
        except json.JSONDecodeError:
            return Response({'error': 'Invalid JSON'}, status=400)

    webhook_secret = getattr(settings, 'CHAPA_WEBHOOK_SECRET', '')
    if request.method == 'POST' and webhook_secret:
        received = (
            request.META.get('HTTP_CHAPA_SIGNATURE', '')
            or request.META.get('HTTP_X_CHAPA_SIGNATURE', '')
            or (payload.get('signature') or '')
        )
        if not received:
            return Response({'error': 'Missing signature'}, status=400)
        expected_candidates = []
        import hashlib
        import hmac
        key = webhook_secret.encode('utf-8')
        expected_candidates.append(hmac.new(key, raw_body, hashlib.sha256).hexdigest())
        expected_candidates.append(hmac.new(key, webhook_secret.encode('utf-8'), hashlib.sha256).hexdigest())
        if not any(hmac.compare_digest(received.lower(), candidate) for candidate in expected_candidates):
            return Response({'error': 'Invalid signature'}, status=403)

    result = chapa_service.process_webhook(payload)
    if not result.get('success'):
        return Response(result, status=400)
    return Response(result)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_callback(request):
    """Handle Chapa return URL after payment."""
    tx_ref = request.query_params.get('tx_ref')
    status_param = request.query_params.get('status')

    if tx_ref:
        result = chapa_service.verify_payment(tx_ref)
        if result.get('success') and result.get('status') == 'success':
            transaction = PaymentTransaction.objects.filter(
                transaction_id=tx_ref, user=request.user
            ).first()
            if transaction is not None:
                _mark_payment_completed(transaction, result.get('reference') or tx_ref)
        return Response({
            'tx_ref': tx_ref,
            'status': status_param,
            'verification': result,
        })
    return Response({'status': status_param})


class AdminPaymentViewSet(viewsets.ReadOnlyModelViewSet):
    """Admin-only view for managing all payments."""
    serializer_class = PaymentTransactionSerializer
    permission_classes = [IsAdminOrSuperAdmin]

    def get_queryset(self):
        qs = PaymentTransaction.objects.all().order_by('-created_at')
        payment_status = self.request.query_params.get('status')
        payment_method = self.request.query_params.get('method')
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        search = self.request.query_params.get('search')

        if payment_status:
            qs = qs.filter(status=payment_status)
        if payment_method:
            qs = qs.filter(payment_method=payment_method)
        if date_from:
            qs = qs.filter(created_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(created_at__date__lte=date_to)
        if search:
            qs = qs.filter(
                Q(transaction_id__icontains=search) |
                Q(user__email__icontains=search) |
                Q(external_transaction_id__icontains=search)
            )
        return qs

    @action(detail=True, methods=['post'])
    def process_refund(self, request, pk=None):
        transaction = self.get_object()
        if transaction.status != PaymentStatus.COMPLETED:
            return Response({'error': 'Only completed payments can be refunded'}, status=400)

        refund_amount = request.data.get('amount', transaction.amount)
        reason = request.data.get('reason', '')

        try:
            refund_amount = Decimal(str(refund_amount))
        except (TypeError, ValueError):
            return Response({'error': 'Invalid refund amount'}, status=400)

        if refund_amount > transaction.amount:
            return Response({'error': 'Refund amount exceeds payment amount'}, status=400)

        refund = PaymentRefund.objects.create(
            payment=transaction,
            amount=refund_amount,
            reason=reason,
            reference=f'REF-{transaction.transaction_id}',
            status=PaymentStatus.PENDING,
        )

        transaction.status = PaymentStatus.REFUNDED if refund_amount == transaction.amount else PaymentStatus.PARTIALLY_REFUNDED
        transaction.save()

        return Response(PaymentRefundSerializer(refund).data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        now = timezone.now()
        today = now.date()
        month_start = today.replace(day=1)

        total_revenue = PaymentTransaction.objects.filter(
            status=PaymentStatus.COMPLETED
        ).aggregate(total=Sum('amount'))['total'] or 0

        monthly_revenue = PaymentTransaction.objects.filter(
            status=PaymentStatus.COMPLETED,
            created_at__date__gte=month_start,
        ).aggregate(total=Sum('amount'))['total'] or 0

        today_revenue = PaymentTransaction.objects.filter(
            status=PaymentStatus.COMPLETED,
            created_at__date=today,
        ).aggregate(total=Sum('amount'))['total'] or 0

        total_transactions = PaymentTransaction.objects.count()
        successful = PaymentTransaction.objects.filter(status=PaymentStatus.COMPLETED).count()
        failed = PaymentTransaction.objects.filter(status=PaymentStatus.FAILED).count()
        pending = PaymentTransaction.objects.filter(status__in=[PaymentStatus.PENDING, PaymentStatus.PROCESSING]).count()

        method_breakdown = PaymentTransaction.objects.filter(
            status=PaymentStatus.COMPLETED,
            created_at__date__gte=month_start,
        ).values('payment_method').annotate(count=Count('id'), total=Sum('amount'))

        return Response({
            'total_revenue': total_revenue,
            'monthly_revenue': monthly_revenue,
            'today_revenue': today_revenue,
            'total_transactions': total_transactions,
            'successful': successful,
            'failed': failed,
            'pending': pending,
            'method_breakdown': list(method_breakdown),
        })
