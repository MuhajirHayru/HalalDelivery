from django.contrib import admin

from .models import SupportTicket, SupportMessage, SupportFAQ


class SupportMessageInline(admin.TabularInline):
    model = SupportMessage
    extra = 0
    readonly_fields = ('sender', 'body', 'created_at')


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'subject', 'user', 'category', 'status', 'priority', 'assigned_to', 'created_at')
    list_filter = ('status', 'priority', 'category')
    search_fields = ('subject', 'user__email')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [SupportMessageInline]


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'ticket', 'sender', 'created_at')
    search_fields = ('ticket__subject', 'sender__email', 'body')


@admin.register(SupportFAQ)
class SupportFAQAdmin(admin.ModelAdmin):
    list_display = ('id', 'question', 'category', 'is_active', 'sort_order')
    list_filter = ('category', 'is_active')
    search_fields = ('question', 'answer')
