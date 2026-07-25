from rest_framework import serializers
from .models import Wallet, WalletTransaction, TransactionType
from decimal import Decimal


class WalletTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WalletTransaction
        fields = ('id', 'wallet', 'user', 'transaction_type', 'amount', 'currency',
                  'reference', 'description', 'balance_after', 'metadata', 'created_at')
        read_only_fields = ('id', 'balance_after', 'created_at')


class WalletTransactionCreateSerializer(serializers.Serializer):
    transaction_type = serializers.ChoiceField(choices=TransactionType.choices)
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    reference = serializers.CharField(max_length=255, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)

    def validate_amount(self, value):
        if value <= Decimal('0'):
            raise serializers.ValidationError('Amount must be greater than zero.')
        return value


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ('id', 'user', 'balance', 'currency', 'is_active', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'balance', 'created_at', 'updated_at')
