from django.contrib import admin
from .models import Wallet, WalletTransaction


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance', 'currency', 'is_active', 'created_at')
    list_filter = ('is_active', 'currency', 'created_at')
    search_fields = ('user__email', 'user__phone')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ('wallet', 'user', 'transaction_type', 'amount', 'currency', 'balance_after', 'created_at')
    list_filter = ('transaction_type', 'currency', 'created_at')
    search_fields = ('wallet__user__email', 'reference', 'description')
    readonly_fields = ('balance_after', 'created_at')
