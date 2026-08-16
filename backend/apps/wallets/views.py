from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction as db_transaction
from django.utils import timezone
from decimal import Decimal

from .models import Wallet, WalletTransaction, TransactionType
from .serializers import WalletSerializer, WalletTransactionSerializer, WalletTransactionCreateSerializer
from ..accounts.permissions import IsOwnerOrAdmin


def _credit_wallet(wallet, user, amount, reference='', description='', metadata=None):
    with db_transaction.atomic():
        wallet.balance += amount
        wallet.save(update_fields=['balance', 'updated_at'])
        return WalletTransaction.objects.create(
            wallet=wallet,
            user=user,
            transaction_type=TransactionType.CREDIT,
            amount=amount,
            currency=wallet.currency,
            reference=reference,
            description=description,
            balance_after=wallet.balance,
            metadata=metadata or {},
        )


class WalletViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WalletSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Wallet.objects.filter(user=self.request.user)

    def list(self, request, *args, **kwargs):
        Wallet.objects.get_or_create(user=request.user)
        return super().list(request, *args, **kwargs)

    def get_object(self):
        return Wallet.objects.get_or_create(user=self.request.user)[0]

    @action(detail=True, methods=['post'])
    def topup(self, request, pk=None):
        wallet = self.get_object()
        serializer = WalletTransactionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        tx_ref = request.data.get('tx_ref') or data.get('reference') or ''
        if not tx_ref:
            return Response(
                {'error': 'A verified payment reference (tx_ref) is required to top up'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from ..payments.models import PaymentTransaction, PaymentStatus
        payment = PaymentTransaction.objects.filter(
            transaction_id=tx_ref,
            user=request.user,
            status=PaymentStatus.COMPLETED,
            order__isnull=True,
        ).first()
        if payment is None:
            return Response(
                {'error': 'No completed payment found for this reference'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if payment.metadata.get('wallet_credited'):
            return Response(
                {'error': 'This payment has already been credited'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if Decimal(str(payment.amount)) != data['amount']:
            return Response(
                {'error': 'Amount does not match the verified payment'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        txn = _credit_wallet(
            wallet, request.user, data['amount'],
            reference=payment.transaction_id,
            description=data.get('description', 'Wallet top-up via Chapa'),
            metadata={'payment_transaction_id': str(payment.id)},
        )
        payment.metadata = {**payment.metadata, 'wallet_credited': True}
        payment.save(update_fields=['metadata', 'updated_at'])
        return Response(WalletTransactionSerializer(txn).data)

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        wallet = self.get_object()
        serializer = WalletTransactionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        amount = data['amount']
        if wallet.balance < amount:
            return Response({'error': 'Insufficient balance.'}, status=status.HTTP_400_BAD_REQUEST)

        order = None
        order_id = request.data.get('order_id')
        if order_id:
            from ..orders.models import Order, OrderStatusHistory, OrderStatus
            try:
                order = Order.objects.get(id=order_id, customer=request.user)
            except Order.DoesNotExist:
                return Response(
                    {'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND
                )
            if Decimal(str(order.total)) != amount:
                return Response(
                    {'error': 'Amount does not match the order total'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if order.payment_status == 'PAID':
                return Response(
                    {'error': 'Order is already paid'}, status=status.HTTP_400_BAD_REQUEST
                )

        with db_transaction.atomic():
            wallet.balance -= amount
            wallet.save(update_fields=['balance', 'updated_at'])
            txn = WalletTransaction.objects.create(
                wallet=wallet,
                user=request.user,
                transaction_type=TransactionType.DEBIT,
                amount=amount,
                currency=wallet.currency,
                reference=request.data.get('reference', '') or (str(order.id) if order else ''),
                description=data.get('description', '') or (f'Payment for order #{order.order_number}' if order else ''),
                balance_after=wallet.balance,
            )
            if order is not None:
                from ..payments.models import PaymentTransaction, PaymentStatus
                PaymentTransaction.objects.create(
                    user=request.user,
                    payment_method='WALLET',
                    amount=amount,
                    currency=wallet.currency or order.currency or 'ETB',
                    status=PaymentStatus.COMPLETED,
                    order=order,
                    transaction_id=txn.reference or f'wallet-{txn.id}',
                    external_transaction_id=f'wallet-txn-{txn.id}',
                    metadata={'wallet_transaction_id': str(txn.id)},
                )
                order.payment_status = 'PAID'
                order.save(update_fields=['payment_status', 'updated_at'])
                OrderStatusHistory.objects.create(
                    order=order,
                    status=OrderStatus.CONFIRMED,
                    notes='Payment confirmed via wallet',
                    updated_by=request.user,
                )
                try:
                    from ..notifications.services import notify_user
                    notify_user(
                        order.customer,
                        'ORDER_STATUS',
                        f'Order #{order.order_number} Paid',
                        'Your order has been paid using your wallet.',
                        data={'order_id': str(order.id), 'status': order.status},
                    )
                except Exception:
                    pass
        return Response(WalletTransactionSerializer(txn).data)


class WalletTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WalletTransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        wallet = Wallet.objects.filter(user=self.request.user).first()
        return WalletTransaction.objects.filter(wallet=wallet).order_by('-created_at') if wallet else WalletTransaction.objects.none()
