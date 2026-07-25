from rest_framework import serializers
from .models import PaymentTransaction, PaymentRefund, SavedPaymentMethod


class PaymentTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentTransaction
        fields = ('id', 'user', 'payment_method', 'status', 'amount', 'currency',
                  'transaction_id', 'external_transaction_id', 'order', 'metadata',
                  'paid_at', 'created_at', 'updated_at')
        read_only_fields = ('id', 'transaction_id', 'paid_at', 'created_at', 'updated_at')


class PaymentRefundSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentRefund
        fields = ('id', 'payment', 'amount', 'reason', 'reference', 'status', 'refund_id', 'metadata', 'created_at', 'updated_at')
        read_only_fields = ('id', 'refund_id', 'created_at', 'updated_at')


class SavedPaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedPaymentMethod
        fields = ('id', 'user', 'method_type', 'last_four', 'brand', 'expiry_month', 'expiry_year', 'is_default', 'is_active', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')