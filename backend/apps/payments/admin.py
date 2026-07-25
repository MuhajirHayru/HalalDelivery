from django.contrib import admin
from .models import PaymentTransaction, PaymentRefund, SavedPaymentMethod


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'user', 'payment_method', 'status', 'amount', 'created_at')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('transaction_id', 'external_transaction_id', 'user__email')
    readonly_fields = ('transaction_id', 'created_at', 'updated_at', 'paid_at')


@admin.register(PaymentRefund)
class PaymentRefundAdmin(admin.ModelAdmin):
    list_display = ('refund_id', 'payment', 'amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('refund_id', 'payment__transaction_id')
    readonly_fields = ('refund_id', 'created_at', 'updated_at')


@admin.register(SavedPaymentMethod)
class SavedPaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('user', 'method_type', 'last_four', 'brand', 'is_default', 'is_active')
    list_filter = ('method_type', 'is_default', 'is_active')
    readonly_fields = ('user', 'created_at', 'updated_at')