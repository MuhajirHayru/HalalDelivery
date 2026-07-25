from django.contrib import admin
from .models import SupportTicket, SupportMessage, FAQ


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'status', 'priority', 'assignee', 'created_at')
    list_filter = ('status', 'priority', 'assignee', 'created_at')
    search_fields = ('user__email', 'subject', 'description')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SupportMessage)
class SupportMessageAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'user', 'is_internal', 'created_at')
    list_filter = ('is_internal', 'created_at')
    search_fields = ('ticket__subject', 'user__email', 'message')


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'category', 'is_published', 'sort_order')
    list_filter = ('category', 'is_published')
    search_fields = ('question', 'answer')
    readonly_fields = ('created_at', 'updated_at')
