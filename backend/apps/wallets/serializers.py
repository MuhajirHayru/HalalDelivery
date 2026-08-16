from rest_framework import serializers
from .models import Wallet, WalletTransaction, TransactionType
from decimal import Decimal


class WalletTransactionSerializer(serializers.ModelSerializer):
    type = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

    class Meta:
        model = WalletTransaction
        fields = ('id', 'wallet', 'user', 'transaction_type', 'type', 'amount', 'currency',
                  'reference', 'description', 'status', 'balance_after', 'metadata', 'created_at')
        read_only_fields = ('id', 'type', 'status', 'balance_after', 'created_at')

    def get_type(self, obj):
        return 'debit' if obj.transaction_type == TransactionType.DEBIT else 'credit'

    def get_status(self, obj):
        return 'completed'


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
    total_spent = serializers.SerializerMethodField()
    total_topups = serializers.SerializerMethodField()
    rewards = serializers.SerializerMethodField()

    class Meta:
        model = Wallet
        fields = ('id', 'user', 'balance', 'currency', 'is_active', 'total_spent',
                  'total_topups', 'rewards', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user', 'balance', 'total_spent', 'total_topups',
                            'rewards', 'created_at', 'updated_at')

    def get_total_spent(self, obj):
        return str(sum(
            (t.amount for t in obj.transactions.filter(transaction_type=TransactionType.DEBIT)),
            Decimal('0'),
        ))

    def get_total_topups(self, obj):
        return str(sum(
            (t.amount for t in obj.transactions.filter(transaction_type=TransactionType.CREDIT)),
            Decimal('0'),
        ))

    def get_rewards(self, obj):
        return '0.00'
