from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction as db_transaction
from django.utils import timezone
from decimal import Decimal

from .models import Wallet, WalletTransaction, TransactionType
from .serializers import WalletSerializer, WalletTransactionSerializer, WalletTransactionCreateSerializer
from ..users.permissions import IsOwnerOrAdmin


class WalletViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WalletSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Wallet.objects.filter(user=self.request.user)

    def get_object(self):
        return Wallet.objects.get_or_create(user=self.request.user)[0]

    @action(detail=True, methods=['post'])
    def topup(self, request, pk=None):
        wallet = self.get_object()
        serializer = WalletTransactionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        with db_transaction.atomic():
            wallet.balance += data['amount']
            wallet.save(update_fields=['balance', 'updated_at'])
            txn = WalletTransaction.objects.create(
                wallet=wallet,
                user=request.user,
                transaction_type=TransactionType.CREDIT,
                amount=data['amount'],
                currency=wallet.currency,
                reference=data.get('reference', ''),
                description=data.get('description', ''),
                balance_after=wallet.balance,
            )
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
        with db_transaction.atomic():
            wallet.balance -= amount
            wallet.save(update_fields=['balance', 'updated_at'])
            txn = WalletTransaction.objects.create(
                wallet=wallet,
                user=request.user,
                transaction_type=TransactionType.DEBIT,
                amount=amount,
                currency=wallet.currency,
                reference=data.get('reference', ''),
                description=data.get('description', ''),
                balance_after=wallet.balance,
            )
        return Response(WalletTransactionSerializer(txn).data)


class WalletTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WalletTransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        wallet = Wallet.objects.filter(user=self.request.user).first()
        return WalletTransaction.objects.filter(wallet=wallet).order_by('-created_at') if wallet else WalletTransaction.objects.none()
